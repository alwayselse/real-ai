import uuid
from sqlalchemy.orm import Session

from app.db.models.session_memory import SessionMemory


def add_session_memory(
    db: Session,
    session_id: str,
    key: str,
    value: str,
) -> SessionMemory:
    """
    Adds ephemeral memory for a session.
    Not user-approved. Not durable.
    """

    memory = SessionMemory(
        id=str(uuid.uuid4()),
        session_id=session_id,
        key=key,
        value=value,
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    return memory
