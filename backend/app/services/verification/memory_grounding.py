from typing import Dict, List

from .schemas import MemoryGroundingReport


def check_memory_grounding(
    answer_text: str,
    approved_memory: Dict[str, Dict[str, str]],
) -> MemoryGroundingReport:
    """
    Checks whether the LLM answer references approved memory.

    This does NOT judge correctness.
    It only checks for grounding signals.
    """

    matched_keys: List[str] = []
    unmatched_keys: List[str] = []

    normalized_answer = answer_text.lower()

    for scope, memory_block in approved_memory.items():
        for key, value in memory_block.items():
            value_str = str(value).lower()

            if value_str and value_str in normalized_answer:
                matched_keys.append(f"{scope}.{key}")
            else:
                unmatched_keys.append(f"{scope}.{key}")

    return MemoryGroundingReport(
        grounded=len(matched_keys) > 0,
        matched_keys=matched_keys,
        unmatched_keys=unmatched_keys,
    )
