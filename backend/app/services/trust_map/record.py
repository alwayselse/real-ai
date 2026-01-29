from sqlalchemy.orm import Session

from app.db.models.trust_event import TrustEvent


def record_trust_event(
    db: Session,
    *,
    project_id: int,
    model: str,
    domain: str,
    error_type: str,
) -> None:
    """
    Records a single trust-related event.

    This function:
    - Does NOT aggregate
    - Does NOT make decisions
    - Does NOT return anything
    """

    event = TrustEvent(
        project_id=project_id,
        model=model,
        domain=domain,
        error_type=error_type,
    )

    db.add(event)
    db.commit()
