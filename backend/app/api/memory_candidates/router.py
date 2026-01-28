from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.deps import get_db
from app.db.models.memory_candidate import MemoryCandidate
from app.db.models.project_memory import ProjectMemory
from .schemas import (
    MemoryCandidateCreate,
    MemoryCandidateResponse,
    MemoryCandidateReview,
)

router = APIRouter(
    prefix="/memory-candidates",
    tags=["memory-candidates"],
)

@router.post("", response_model=MemoryCandidateResponse)
def create_memory_candidate(
    payload: MemoryCandidateCreate,
    db: Session = Depends(get_db),
):
    candidate = MemoryCandidate(
        project_id=payload.project_id,
        content=payload.content,
        scope=payload.scope,
        source_claim=payload.source_claim,
    )

    db.add(candidate)
    db.commit()
    db.refresh(candidate)

    return MemoryCandidateResponse(
        id=candidate.id,
        project_id=candidate.project_id,
        content=candidate.content,
        scope=candidate.scope,
        source_claim=candidate.source_claim,
        approved=candidate.approved,
        rejected=candidate.rejected,
        created_at=candidate.created_at.isoformat(),
        reviewed_at=None,
    )


@router.post("/{candidate_id}/review", response_model=MemoryCandidateResponse)
def review_memory_candidate(
    candidate_id: int,
    payload: MemoryCandidateReview,
    db: Session = Depends(get_db),
):
    candidate = db.query(MemoryCandidate).get(candidate_id)

    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    if candidate.approved or candidate.rejected:
        raise HTTPException(status_code=400, detail="Candidate already reviewed")

    candidate.reviewed_at = datetime.utcnow()

    if payload.approve:
        candidate.approved = True

        # 🔒 THIS is the only place memory is written
        memory = ProjectMemory(
            project_id=candidate.project_id,
            key="learned_fact",
            value=candidate.content,
            approved=True,
        )
        db.add(memory)
    else:
        candidate.rejected = True

    db.commit()
    db.refresh(candidate)

    return MemoryCandidateResponse(
        id=candidate.id,
        project_id=candidate.project_id,
        content=candidate.content,
        scope=candidate.scope,
        source_claim=candidate.source_claim,
        approved=candidate.approved,
        rejected=candidate.rejected,
        created_at=candidate.created_at.isoformat(),
        reviewed_at=candidate.reviewed_at.isoformat(),
    )
