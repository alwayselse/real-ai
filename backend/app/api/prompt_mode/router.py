import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.api.prompt_mode.schemas import PromptModeSet
from app.db.models.prompt_mode import PromptMode

router = APIRouter(prefix="/prompt-mode", tags=["prompt-mode"])

@router.get("/{session_id}")
def get_prompt_mode(
    session_id: str,
    db: Session = Depends(get_db),
):
    return (
        db.query(PromptMode)
        .filter(PromptMode.session_id == session_id)
        .order_by(PromptMode.created_at.desc())
        .first()
    )

@router.post("/{session_id}")
def set_prompt_mode(
    session_id: str,
    payload: PromptModeSet,
    db: Session = Depends(get_db),
):
    prompt_mode = PromptMode(
        id=str(uuid.uuid4()),
        session_id=session_id,
        content=payload.content,
    )

    db.add(prompt_mode)
    db.commit()
    db.refresh(prompt_mode)

    return prompt_mode
