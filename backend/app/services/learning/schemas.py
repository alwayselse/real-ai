from pydantic import BaseModel
from typing import Optional


class ClaimDiff(BaseModel):
    original_claim: str
    rejected_text: Optional[str]
    remaining_text: Optional[str]
    diff_type: str

class MemoryCandidate(BaseModel):
    content: str
    scope: str  # "user" | "project"
    source_claim: str
    confidence: str
    approved: bool
