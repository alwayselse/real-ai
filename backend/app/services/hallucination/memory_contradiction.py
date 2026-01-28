from typing import Dict, List

from .schemas import (
    Claim,
    MemoryContradiction,
    MemoryContradictionReport,
)


NEGATION_MARKERS = [
    " not ",
    " never ",
    " no ",
    " doesn't ",
    " does not ",
    " cannot ",
    " isn't ",
    " is not ",
]


def check_memory_contradictions(
    claims: List[Claim],
    approved_memory: Dict[str, Dict[str, str]],
) -> MemoryContradictionReport:
    """
    Checks claims for direct contradictions with approved memory.

    This does NOT detect hallucinations.
    It only flags explicit conflicts.
    """

    contradictions: List[MemoryContradiction] = []

    flattened_memory = []

    for scope, memory_block in approved_memory.items():
        for key, value in memory_block.items():
            flattened_memory.append(
                (f"{scope}.{key}", str(value).lower())
            )

    for claim in claims:
        claim_text_lower = claim.text.lower()

        for memory_key, memory_value in flattened_memory:
            if not memory_value:
                continue

            overlap = any(
                token in claim_text_lower
                for token in memory_value.split()
            )

            has_negation = any(
                neg in claim_text_lower
                for neg in NEGATION_MARKERS
            )

            if overlap and has_negation:
                contradictions.append(
                    MemoryContradiction(
                        claim_text=claim.text,
                        memory_key=memory_key,
                        reason="Claim negates approved memory",
                    )
                )

    return MemoryContradictionReport(
        contradictions=contradictions
    )
