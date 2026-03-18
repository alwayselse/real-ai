from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.db.models.user_correction import UserCorrection
from app.db.models.memory_candidate import MemoryCandidate
from app.services.learning.claim_diff import diff_claim_with_correction
from app.services.learning.memory_candidate import extract_memory_candidate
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
    """
    Submit a user correction and automatically create memory candidate.
    
    **Learning Pipeline:**
    1. User corrects a claim
    2. System extracts what was rejected vs what remains
    3. If remaining text is valuable, creates memory candidate
    4. Admin reviews and approves/rejects candidate
    5. Approved candidates become project memory
    """
    correction = UserCorrection(
        project_id=payload.project_id,
        claim_text=payload.claim_text,
        claim_index=payload.claim_index,
        user_comment=payload.user_comment,
    )

    db.add(correction)
    db.commit()
    db.refresh(correction)
    
    # Auto-create memory candidate from correction
    try:
        # Diff the claim against user comment
        claim_diff = diff_claim_with_correction(
            claim_text=correction.claim_text,
            user_comment=correction.user_comment
        )
        
        # Extract memory candidate if there's remaining valuable text
        candidate = extract_memory_candidate(
            diff=claim_diff,
            scope="project"
        )
        
        if candidate:
            memory_candidate = MemoryCandidate(
                project_id=correction.project_id,
                content=candidate.content,
                scope=candidate.scope,
                source_claim=candidate.source_claim,
                approved=False,
                rejected=False
            )
            db.add(memory_candidate)
            db.commit()
            
            print(f"✅ Created memory candidate from correction {correction.id}")
    
    except Exception as e:
        # Don't fail the correction if memory candidate creation fails
        print(f"⚠️  Failed to create memory candidate: {e}")

    return UserCorrectionResponse(
        id=correction.id,
        project_id=correction.project_id,
        claim_text=correction.claim_text,
        claim_index=correction.claim_index,
        user_comment=correction.user_comment,
        created_at=correction.created_at.isoformat(),
    )
