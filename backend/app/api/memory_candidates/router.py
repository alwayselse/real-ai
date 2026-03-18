from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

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
        # Generate a meaningful key from content
        key = f"fact_{candidate.id}"
        
        memory = ProjectMemory(
            project_id=candidate.project_id,
            key=key,
            value=candidate.content,
            approved=True,
            source="learned"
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


@router.get("/pending", response_model=list[MemoryCandidateResponse])
def list_pending_candidates(
    project_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """
    List all pending memory candidates awaiting review.
    
    **Filter by project_id** to see candidates for specific project.
    """
    from typing import Optional
    
    query = db.query(MemoryCandidate).filter(
        MemoryCandidate.approved == False,
        MemoryCandidate.rejected == False
    )
    
    if project_id:
        query = query.filter(MemoryCandidate.project_id == project_id)
    
    candidates = query.order_by(MemoryCandidate.created_at.desc()).all()
    
    return [
        MemoryCandidateResponse(
            id=c.id,
            project_id=c.project_id,
            content=c.content,
            scope=c.scope,
            source_claim=c.source_claim,
            approved=c.approved,
            rejected=c.rejected,
            created_at=c.created_at.isoformat(),
            reviewed_at=c.reviewed_at.isoformat() if c.reviewed_at else None
        )
        for c in candidates
    ]
