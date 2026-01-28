import re
from typing import List

from .schemas import Claim, ClaimExtractionReport


SENTENCE_PATTERN = re.compile(
    r'([^.!?]+[.!?])',
    re.MULTILINE
)


def extract_claims(answer_text: str) -> ClaimExtractionReport:
    """
    Extracts explicit claims from an LLM answer.

    This function:
    - Does NOT judge truth
    - Does NOT check memory
    - Does NOT detect hallucinations
    """

    claims: List[Claim] = []

    for match in SENTENCE_PATTERN.finditer(answer_text):
        sentence = match.group().strip()

        if not sentence:
            continue

        claims.append(
            Claim(
                text=sentence,
                start_index=match.start(),
                end_index=match.end(),
                claim_type="declarative",
            )
        )

    return ClaimExtractionReport(claims=claims)
