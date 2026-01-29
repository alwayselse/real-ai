from sqlalchemy.orm import Session

from app.db.models.output_event import OutputEvent


def record_output_event(
    db: Session,
    *,
    project_id: int,
    model: str,
    domain: str,
) -> None:
    """
    Records one completed model output.

    No aggregation.
    No decisions.
    No return value.
    """

    event = OutputEvent(
        project_id=project_id,
        model=model,
        domain=domain,
    )

    db.add(event)
    db.commit()
