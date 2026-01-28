from pydantic import BaseModel
from typing import List


class Claim(BaseModel):
    text: str
    start_index: int
    end_index: int
    claim_type: str  # e.g. "declarative"


class ClaimExtractionReport(BaseModel):
    claims: List[Claim]

class MemoryContradiction(BaseModel):
    claim_text: str
    memory_key: str
    reason: str


class MemoryContradictionReport(BaseModel):
    contradictions: list[MemoryContradiction]


class Overclaim(BaseModel):
    claim_text: str
    memory_key: str
    reason: str


class OverclaimReport(BaseModel):
    overclaims: list[Overclaim]

class HallucinationReport(BaseModel):
    contradictions: MemoryContradictionReport
    overclaims: OverclaimReport
