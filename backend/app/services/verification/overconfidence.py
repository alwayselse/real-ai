import re
from typing import List

from .schemas import OverconfidenceSignal, OverconfidenceReport
ABSOLUTE_PHRASES = [
    r"\balways\b",
    r"\bnever\b",
    r"\bguaranteed\b",
    r"\bwithout a doubt\b",
    r"\bproves that\b",
    r"\bclearly\b",
    r"\bfundamentally\b",
    r"\bobjectively\b",
    r"\bthe truth is\b",
]

COMPILED_PATTERNS = [
    re.compile(pattern, re.IGNORECASE) for pattern in ABSOLUTE_PHRASES
]

def detect_overconfidence(text: str) -> OverconfidenceReport:
    """
    Detects linguistically overconfident phrases in LLM output.

    This function:
    - Does NOT judge correctness
    - Does NOT mutate state
    - Is deterministic and auditable
    """

    signals: List[OverconfidenceSignal] = []
    for pattern in COMPILED_PATTERNS:
        for match in pattern.finditer(text):
                    signals.append(
                OverconfidenceSignal(
                    phrase=match.group(),
                    start_index=match.start(),
                    end_index=match.end(),
                    category="absolute_claim",
                )
            )

    return OverconfidenceReport(
        detected=len(signals) > 0,
        signals=signals,
    )

from app.services.verification.overconfidence import detect_overconfidence

text = "This system always works and is fundamentally correct."
report = detect_overconfidence(text)

print(report.model_dump())
    
