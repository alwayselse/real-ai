from pydantic import BaseModel
from typing import Optional


class MemoryCreate(BaseModel):
    key: str
    value: str


class MemoryUpdate(BaseModel):
    key: Optional[str] = None
    value: Optional[str] = None
    approved: Optional[bool] = None


class MemoryResponse(BaseModel):
    id: int
    project_id: Optional[str] = None
    key: str
    value: str
    approved: bool
    source: str
    created_at: str
