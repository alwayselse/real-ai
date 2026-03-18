"""
Project API schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    session_count: int
    memory_count: int
    created_at: str
    updated_at: str


class ProjectMemorySummary(BaseModel):
    id: int
    key: str
    value: str
    approved: bool
    source: str
    created_at: str


class ProjectSessionSummary(BaseModel):
    id: str
    title: str
    message_count: int
    created_at: str
    updated_at: str


class ProjectDetailResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    session_count: int
    memory_count: int
    created_at: str
    updated_at: str
    memories: List[ProjectMemorySummary]
    sessions: List[ProjectSessionSummary]
