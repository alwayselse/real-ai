from sqlalchemy.orm import Session

from app.services.memory_retrieval import get_effective_memory
from app.services.trust_context import get_trust_context
from app.services.trust_map.nudges import generate_trust_nudges
from app.db.models.prompt_mode import PromptMode


def assemble_prompt(
    *,
    db: Session,
    user_query: str,
    project_id: str | None = None,
    session_id: str | None = None,
    model_name: str | None = None,
    domain: str | None = None,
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
            system_lines: list[str] = [prompt_mode.content.strip()]

            # Trust-aware nudges (Step 5C — advisory only)
            if model_name and domain:
                trust_context = get_trust_context(
                    db=db,
                    model_name=model_name,
                    domain=domain,
                )

                if trust_context:
                    nudges = generate_trust_nudges(trust_context)

                    if nudges:
                        system_lines.append("")
                        system_lines.append(
                            "Advisory (non-binding, based on historical observations):"
                        )
                        for nudge in nudges:
                            system_lines.append(f"- {nudge}")

            sections.append(
                "SYSTEM:\n" + "\n".join(system_lines)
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

    # 3️⃣ TRUST CONTEXT — Observational only (Step 5A)
    if model_name and domain:
        trust_context = get_trust_context(
            db=db,
            model_name=model_name,
            domain=domain,
        )
    else:
        trust_context = None

    if trust_context:
        trust_lines = [
            "TRUST CONTEXT (OBSERVATIONAL — NOT INSTRUCTIONS)",
            "",
            "This data reflects historical observations only.",
            "It does not determine truth or correctness.",
            "",
            f"Model: {trust_context['model']}",
            f"Domain: {trust_context['domain']}",
            "",
            f"Observed error rate: {trust_context['observations']['error_rate']}",
            f"Total observations: {trust_context['observations']['total_events']}",
            "Common failure modes: "
            + ", ".join(trust_context['observations']['common_failure_modes']),
            "",
            f"Data stability: {trust_context['stability']}",
        ]

        sections.append("\n".join(trust_lines))

    # 4️⃣ TASK — User query (always last)
    sections.append(
        "TASK:\n"
        f"{user_query.strip()}"
    )

    return "\n\n".join(sections)
