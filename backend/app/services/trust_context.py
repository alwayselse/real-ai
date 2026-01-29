from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from app.db.models.trust_event import TrustEvent


def get_trust_context(
    db: Session,
    *,
    model_name: str,
    domain: str
) -> Optional[Dict[str, Any]]:
    """
    READ-ONLY trust context.

    Guarantees:
    - No writes
    - No routing logic
    - No behavioral instructions
    - Pure historical observation
    """

    events = (
        db.query(TrustEvent)
        .filter(
            TrustEvent.model_name == model_name,
            TrustEvent.domain == domain
        )
        .all()
    )

    if not events:
        return None

    total = len(events)
    errors = sum(1 for e in events if e.is_error)

    error_types = {}
    for e in events:
        if e.error_type:
            error_types[e.error_type] = error_types.get(e.error_type, 0) + 1

    common_failures = sorted(
        error_types.items(),
        key=lambda x: x[1],
        reverse=True
    )

    error_rate = errors / total if total else 0.0

    stability = (
        "low" if total < 10
        else "medium" if total < 50
        else "high"
    )

    return {
        "model": model_name,
        "domain": domain,
        "observations": {
            "total_events": total,
            "error_rate": round(error_rate, 3),
            "common_failure_modes": [k for k, _ in common_failures[:3]]
        },
        "stability": stability
    }
