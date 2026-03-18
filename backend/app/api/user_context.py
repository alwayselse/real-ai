"""
User Context Dashboard API

Provides endpoints for managing single-user memory context:
- View memory statistics
- List and manage memories
- Approve/delete memory candidates
- Track memory usage impact
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime

from app.db.deps import get_db
from app.db.models.user_memory import UserMemory
from app.db.models.conversation_log import ConversationLog


router = APIRouter(prefix="/user-context", tags=["user-context"])


@router.get("/summary")
def get_user_context_summary(db: Session = Depends(get_db)):
    """
    Get summary statistics about user's context data.
    
    Returns:
    - Total memories (approved + pending)
    - Approved count
    - Pending review count
    - Total conversations logged
    """
    
    total_memories = db.query(UserMemory).count()
    approved_count = db.query(UserMemory).filter(UserMemory.approved == True).count()
    pending_count = total_memories - approved_count
    
    total_conversations = db.query(ConversationLog).count()
    
    # Get recent activity
    recent_memories = (
        db.query(UserMemory)
        .order_by(UserMemory.created_at.desc())
        .limit(5)
        .all()
    )
    
    return {
        "total_memories": total_memories,
        "approved_memories": approved_count,
        "pending_review": pending_count,
        "total_conversations": total_conversations,
        "recent_memories": [
            {
                "id": m.id,
                "key": m.key,
                "value": m.value,
                "approved": m.approved,
                "created_at": m.created_at,
            }
            for m in recent_memories
        ]
    }


@router.get("/memories")
def list_user_memories(
    db: Session = Depends(get_db),
    filter: Optional[str] = Query(None, regex="^(all|approved|pending)$"),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
):
    """
    List all user memories with optional filtering.
    
    Filters:
    - all: Show everything
    - approved: Only approved memories
    - pending: Only pending review
    """
    
    query = db.query(UserMemory)
    
    if filter == "approved":
        query = query.filter(UserMemory.approved == True)
    elif filter == "pending":
        query = query.filter(UserMemory.approved == False)
    
    total = query.count()
    
    memories = (
        query
        .order_by(UserMemory.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    
    return {
        "total": total,
        "filter": filter or "all",
        "memories": [
            {
                "id": m.id,
                "key": m.key,
                "value": m.value,
                "approved": m.approved,
                "source": m.source,
                "created_at": m.created_at,
            }
            for m in memories
        ]
    }


@router.put("/memories/{memory_id}/approve")
def approve_memory(
    memory_id: str,
    db: Session = Depends(get_db)
):
    """
    Approve a memory candidate.
    
    Once approved, this memory will be included in future prompt contexts.
    """
    
    memory = db.query(UserMemory).filter(UserMemory.id == memory_id).first()
    
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")
    
    memory.approved = True
    db.commit()
    db.refresh(memory)
    
    return {
        "success": True,
        "memory": {
            "id": memory.id,
            "key": memory.key,
            "value": memory.value,
            "approved": memory.approved,
        }
    }


@router.delete("/memories/{memory_id}")
def delete_memory(
    memory_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a memory (approved or pending).
    """
    
    memory = db.query(UserMemory).filter(UserMemory.id == memory_id).first()
    
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")
    
    db.delete(memory)
    db.commit()
    
    return {
        "success": True,
        "message": f"Memory '{memory.key}' deleted"
    }


@router.put("/memories/{memory_id}")
def update_memory(
    memory_id: str,
    key: str,
    value: str,
    db: Session = Depends(get_db)
):
    """
    Update a memory's key or value.
    """
    
    memory = db.query(UserMemory).filter(UserMemory.id == memory_id).first()
    
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")
    
    memory.key = key
    memory.value = value
    db.commit()
    db.refresh(memory)
    
    return {
        "success": True,
        "memory": {
            "id": memory.id,
            "key": memory.key,
            "value": memory.value,
            "approved": memory.approved,
        }
    }


@router.get("/impact")
def get_memory_impact(db: Session = Depends(get_db)):
    """
    Show how memories have been used in conversations.
    
    Returns statistics about memory usage and effectiveness.
    """
    
    approved_memories = (
        db.query(UserMemory)
        .filter(UserMemory.approved == True)
        .all()
    )
    
    # Get conversations that used memory context
    # (This is inferred - conversations with session_id used prompt assembly)
    conversations_with_context = (
        db.query(ConversationLog)
        .filter(ConversationLog.session_id.isnot(None))
        .count()
    )
    
    total_conversations = db.query(ConversationLog).count()
    
    # Calculate average confidence with/without context
    avg_confidence_with_context = (
        db.query(func.avg(ConversationLog.confidence_score))
        .filter(
            ConversationLog.session_id.isnot(None),
            ConversationLog.confidence_score.isnot(None)
        )
        .scalar() or 0.0
    )
    
    avg_confidence_without_context = (
        db.query(func.avg(ConversationLog.confidence_score))
        .filter(
            ConversationLog.session_id.is_(None),
            ConversationLog.confidence_score.isnot(None)
        )
        .scalar() or 0.0
    )
    
    return {
        "total_approved_memories": len(approved_memories),
        "conversations_using_context": conversations_with_context,
        "total_conversations": total_conversations,
        "avg_confidence_with_context": round(avg_confidence_with_context, 3),
        "avg_confidence_without_context": round(avg_confidence_without_context, 3),
        "confidence_improvement": round(
            avg_confidence_with_context - avg_confidence_without_context, 3
        ),
        "memories": [
            {
                "key": m.key,
                "value": m.value,
                "created_at": m.created_at,
            }
            for m in approved_memories
        ]
    }
