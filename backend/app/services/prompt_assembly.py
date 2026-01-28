from sqlalchemy.orm import Session

from app.services.memory_retrieval import get_effective_memory
from app.db.models.prompt_mode import PromptMode


def assemble_prompt(
    *,
    db: Session,
    user_query: str,
    project_id: str | None = None,
    session_id: str | None = None,
) -> str:
    """
    Builds the final prompt string following Real-AI rules.
    No LLM calls. No verification. Pure assembly.
    """

    sections: list[str] = []

    # 1️⃣ SYSTEM — Prompt Mode (behavior only)
    if session_id:
        prompt_mode = (
            db.query(PromptMode)
            .filter(PromptMode.session_id == session_id)
            .order_by(PromptMode.created_at.desc())
            .first()
        )

        if prompt_mode:
            sections.append(
                "SYSTEM:\n"
                f"{prompt_mode.content.strip()}"
            )

    # 2️⃣ MEMORY — Effective approved memory
    memory = get_effective_memory(
        db,
        project_id=project_id,
        session_id=session_id,
    )

    if memory:
        memory_lines = [
            f"- {key}: {value}" for key, value in memory.items()
        ]
        sections.append(
            "CONTEXT (APPROVED MEMORY):\n"
            + "\n".join(memory_lines)
        )

    # 3️⃣ TASK — User query (always last)
    sections.append(
        "TASK:\n"
        f"{user_query.strip()}"
    )

    return "\n\n".join(sections)
