from typing import Optional

from .schemas import ClaimDiff, MemoryCandidate


def extract_memory_candidate(
    diff: ClaimDiff,
    scope: str = "project",
) -> Optional[MemoryCandidate]:
    """
    Extracts a proposed memory candidate from a claim diff.

    This does NOT approve or store memory.
    """

    if not diff.remaining_text:
        return None

    cleaned = diff.remaining_text.strip()
    cleaned = cleaned.rstrip(".").strip()

    ABSOLUTES = [
        "always",
        "never",
        "guaranteed",
        "objectively",
        "without a doubt",
    ]

    lowered = cleaned.lower()

    if any(word in lowered for word in ABSOLUTES):
        return None

    return MemoryCandidate(
        content=cleaned,
        scope=scope,
        source_claim=diff.original_claim,
        confidence="low",
        approved=False,
    )
