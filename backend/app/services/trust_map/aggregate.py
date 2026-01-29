from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.models.trust_event import TrustEvent
from .schemas import TrustAggregate, TrustAggregateWindow


def _window_start(window: str) -> datetime | None:
    now = datetime.utcnow()

    if window == "last_24h":
        return now - timedelta(hours=24)
    if window == "last_7d":
        return now - timedelta(days=7)
    if window == "last_30d":
        return now - timedelta(days=30)

    return None  # all_time


def aggregate_trust_events(
    db: Session,
    *,
    project_id: int,
    window: str = "all_time",
) -> TrustAggregateWindow:
    """
    Aggregates trust events by model × domain × error_type.

    Read-only. Deterministic. No side effects.
    """

    query = (
        db.query(
            TrustEvent.model,
            TrustEvent.domain,
            TrustEvent.error_type,
            func.count().label("count"),
        )
        .filter(TrustEvent.project_id == project_id)
    )

    start = _window_start(window)
    if start:
        query = query.filter(TrustEvent.created_at >= start)

    rows = (
        query.group_by(
            TrustEvent.model,
            TrustEvent.domain,
            TrustEvent.error_type,
        )
        .all()
    )

    aggregates = [
        TrustAggregate(
            model=row.model,
            domain=row.domain,
            error_type=row.error_type,
            count=row.count,
        )
        for row in rows
    ]

    return TrustAggregateWindow(
        window=window,
        aggregates=aggregates,
    )
