from pydantic import BaseModel
from typing import List


class OverconfidenceSignal(BaseModel):
    phrase: str
    start_index: int
    end_index: int
    category: str


class OverconfidenceReport(BaseModel):
    detected: bool
    signals: List[OverconfidenceSignal]

class MemoryGroundingReport(BaseModel):
    grounded: bool
    matched_keys: list[str]
    unmatched_keys: list[str]

class ConfidenceScoreReport(BaseModel):
    score: float
    components: dict[str, float]

class VerificationReport(BaseModel):
    overconfidence: OverconfidenceReport
    memory_grounding: MemoryGroundingReport
    confidence: ConfidenceScoreReport
