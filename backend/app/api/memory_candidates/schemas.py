from pydantic import BaseModel
from typing import Optional


class MemoryCandidateCreate(BaseModel):
    project_id: int
    content: str
    scope: str
    source_claim: str


class MemoryCandidateResponse(BaseModel):
    id: int
    project_id: int
    content: str
    scope: str
    source_claim: str
    approved: bool
    rejected: bool
    created_at: str
    reviewed_at: Optional[str]


class MemoryCandidateReview(BaseModel):
    approve: bool
