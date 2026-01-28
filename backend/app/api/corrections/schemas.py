from pydantic import BaseModel
from typing import Optional


class UserCorrectionCreate(BaseModel):
    project_id: int
    claim_text: str
    claim_index: int
    user_comment: Optional[str] = None


class UserCorrectionResponse(BaseModel):
    id: int
    project_id: int
    claim_text: str
    claim_index: int
    user_comment: Optional[str]
    created_at: str

