from typing import Dict, List

from .schemas import (
    Claim,
    Overclaim,
    OverclaimReport,
)
from app.services.verification.overconfidence import OverconfidenceReport


def classify_overclaims(
    claims: List[Claim],
    approved_memory: Dict[str, Dict[str, str]],
    overconfidence: OverconfidenceReport,
) -> OverclaimReport:
    """
    Detects claims that extend approved memory with unjustified certainty.

    This does NOT declare hallucinations.
    """

    overclaims: List[Overclaim] = []

    flattened_memory = []

    for scope, memory_block in approved_memory.items():
        for key, value in memory_block.items():
            flattened_memory.append(
                (f"{scope}.{key}", str(value).lower())
            )

    overconfident_phrases = [
        signal.phrase.lower()
        for signal in overconfidence.signals
    ]

    for claim in claims:
        claim_text_lower = claim.text.lower()

        for memory_key, memory_value in flattened_memory:
            if not memory_value:
                continue

            overlaps_memory = any(
                token in claim_text_lower
                for token in memory_value.split()
            )

            has_overconfidence = any(
                phrase in claim_text_lower
                for phrase in overconfident_phrases
            )

            if overlaps_memory and has_overconfidence:
                overclaims.append(
                    Overclaim(
                        claim_text=claim.text,
                        memory_key=memory_key,
                        reason="Claim extends approved memory with absolute language",
                    )
                )

    return OverclaimReport(overclaims=overclaims)
