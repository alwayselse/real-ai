from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models.trust_event import TrustEvent
from app.db.models.output_event import OutputEvent
from .schemas import TrustRate, TrustRateWindow


def _window_start(window: str) -> datetime | None:
    now = datetime.utcnow()

    if window == "last_24h":
        return now - timedelta(hours=24)
    if window == "last_7d":
        return now - timedelta(days=7)
    if window == "last_30d":
        return now - timedelta(days=30)

    return None  # all_time


def compute_trust_rates(
    db: Session,
    *,
    project_id: int,
    window: str = "all_time",
) -> TrustRateWindow:
    """
    Computes error rates per model × domain × error_type.

    Read-only. Deterministic. No side effects.
    """

    outputs_q = (
        db.query(
            OutputEvent.model,
            OutputEvent.domain,
            func.count().label("output_count"),
        )
        .filter(OutputEvent.project_id == project_id)
    )

    start = _window_start(window)
    if start:
        outputs_q = outputs_q.filter(OutputEvent.created_at >= start)

    outputs = {
        (row.model, row.domain): row.output_count
        for row in outputs_q.group_by(
            OutputEvent.model,
            OutputEvent.domain,
        ).all()
    }

    errors_q = (
        db.query(
            TrustEvent.model,
            TrustEvent.domain,
            TrustEvent.error_type,
            func.count().label("error_count"),
        )
        .filter(TrustEvent.project_id == project_id)
    )

    if start:
        errors_q = errors_q.filter(TrustEvent.created_at >= start)

    error_rows = errors_q.group_by(
        TrustEvent.model,
        TrustEvent.domain,
        TrustEvent.error_type,
    ).all()

    rates: list[TrustRate] = []

    for row in error_rows:
        key = (row.model, row.domain)
        output_count = outputs.get(key, 0)

        if output_count == 0:
            continue

        rate = row.error_count / output_count

        rates.append(
            TrustRate(
                model=row.model,
                domain=row.domain,
                error_type=row.error_type,
                error_count=row.error_count,
                output_count=output_count,
                rate=round(rate, 4),
            )
        )

    return TrustRateWindow(
        window=window,
        rates=rates,
    )
