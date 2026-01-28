from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.db.models.user_correction import UserCorrection
from .schemas import (
    UserCorrectionCreate,
    UserCorrectionResponse,
)

router = APIRouter(prefix="/corrections", tags=["corrections"])

@router.post("", response_model=UserCorrectionResponse)
def create_correction(
    payload: UserCorrectionCreate,
    db: Session = Depends(get_db),
):
    correction = UserCorrection(
        project_id=payload.project_id,
        claim_text=payload.claim_text,
        claim_index=payload.claim_index,
        user_comment=payload.user_comment,
    )

    db.add(correction)
    db.commit()
    db.refresh(correction)

    return UserCorrectionResponse(
        id=correction.id,
        project_id=correction.project_id,
        claim_text=correction.claim_text,
        claim_index=correction.claim_index,
        user_comment=correction.user_comment,
        created_at=correction.created_at.isoformat(),
    )
