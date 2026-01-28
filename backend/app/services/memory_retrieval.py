from sqlalchemy.orm import Session

from app.db.models.user_memory import UserMemory
from app.db.models.project_memory import ProjectMemory
from app.db.models.session_memory import SessionMemory


def get_effective_memory(
    db: Session,
    project_id: str | None = None,
    session_id: str | None = None,
) -> dict[str, str]:
    """
    Returns the effective memory map following Real-AI rules:
    - Approved only
    - Project > User > Session
    - Newer overrides older (same key)
    """

    memory: dict[str, str] = {}

    # 1️⃣ User Memory (approved, global)
    user_memories = (
        db.query(UserMemory)
        .filter(UserMemory.approved.is_(True))
        .order_by(UserMemory.created_at)
        .all()
    )

    for m in user_memories:
        memory[m.key] = m.value

    # 2️⃣ Project Memory (approved, overrides user)
    if project_id:
        project_memories = (
            db.query(ProjectMemory)
            .filter(
                ProjectMemory.project_id == project_id,
                ProjectMemory.approved.is_(True),
            )
            .order_by(ProjectMemory.created_at)
            .all()
        )

        for m in project_memories:
            memory[m.key] = m.value

    # 3️⃣ Session Memory (ephemeral, lowest priority)
    if session_id:
        session_memories = (
            db.query(SessionMemory)
            .filter(SessionMemory.session_id == session_id)
            .order_by(SessionMemory.created_at)
            .all()
        )

        for m in session_memories:
            # Only set if not already defined
            memory.setdefault(m.key, m.value)

    return memory
