"""
Session API Router
Handles session CRUD operations
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.db.deps import get_db
from app.services.session_manager import SessionManager
from app.services.context_manager import ContextManager


router = APIRouter(prefix="/sessions", tags=["sessions"])


# ============= Schemas =============

class SessionCreate(BaseModel):
    title: Optional[str] = "New Conversation"
    is_temporary: bool = False
    context_strategy: str = "rolling"
    max_context_messages: int = 10


class SessionUpdate(BaseModel):
    title: Optional[str] = None
    context_strategy: Optional[str] = None
    max_context_messages: Optional[int] = None


class SessionResponse(BaseModel):
    id: str
    title: str
    message_count: int
    created_at: str
    updated_at: str
    last_message_at: Optional[str]
    context_strategy: str
    max_context_messages: int
    is_archived: bool
    is_temporary: bool

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    request_id: str
    turn_number: Optional[int]
    user_query: str
    ai_answer: str
    confidence_score: Optional[float]
    created_at: Optional[str]
    model_id: str


class SessionWithMessages(BaseModel):
    session: SessionResponse
    messages: List[MessageResponse]


# ============= Endpoints =============

@router.post("/", response_model=SessionResponse)
def create_session(
    data: SessionCreate,
    db: Session = Depends(get_db)
):
    """Create a new chat session"""
    manager = SessionManager(db)
    session = manager.create_session(
        title=data.title,
        is_temporary=data.is_temporary,
        context_strategy=data.context_strategy,
        max_context_messages=data.max_context_messages
    )
    
    return SessionResponse(
        id=session.id,
        title=session.title,
        message_count=session.message_count,
        created_at=session.created_at.isoformat() if session.created_at else "",
        updated_at=session.updated_at.isoformat() if session.updated_at else "",
        last_message_at=session.last_message_at.isoformat() if session.last_message_at else None,
        context_strategy=session.context_strategy,
        max_context_messages=session.max_context_messages,
        is_archived=session.is_archived,
        is_temporary=session.is_temporary
    )


@router.get("/", response_model=List[SessionResponse])
def list_sessions(
    limit: int = 50,
    include_archived: bool = False,
    include_temporary: bool = False,
    db: Session = Depends(get_db)
):
    """List all sessions ordered by most recent"""
    manager = SessionManager(db)
    sessions = manager.list_sessions(
        limit=limit,
        include_archived=include_archived,
        include_temporary=include_temporary
    )
    
    return [
        SessionResponse(
            id=s.id,
            title=s.title,
            message_count=s.message_count,
            created_at=s.created_at.isoformat() if s.created_at else "",
            updated_at=s.updated_at.isoformat() if s.updated_at else "",
            last_message_at=s.last_message_at.isoformat() if s.last_message_at else None,
            context_strategy=s.context_strategy,
            max_context_messages=s.max_context_messages,
            is_archived=s.is_archived,
            is_temporary=s.is_temporary
        )
        for s in sessions
    ]


@router.get("/{session_id}", response_model=SessionWithMessages)
def get_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get a session with all its messages"""
    manager = SessionManager(db)
    session = manager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    messages = manager.get_session_messages(session_id)
    
    return SessionWithMessages(
        session=SessionResponse(
            id=session.id,
            title=session.title,
            message_count=session.message_count,
            created_at=session.created_at.isoformat() if session.created_at else "",
            updated_at=session.updated_at.isoformat() if session.updated_at else "",
            last_message_at=session.last_message_at.isoformat() if session.last_message_at else None,
            context_strategy=session.context_strategy,
            max_context_messages=session.max_context_messages,
            is_archived=session.is_archived,
            is_temporary=session.is_temporary
        ),
        messages=[
            MessageResponse(
                request_id=msg.request_id,
                turn_number=msg.turn_number,
                user_query=msg.user_query,
                ai_answer=msg.ai_answer,
                confidence_score=msg.confidence_score,
                created_at=msg.created_at.isoformat() if msg.created_at else None,
                model_id=msg.model_id
            )
            for msg in messages
        ]
    )


@router.patch("/{session_id}", response_model=SessionResponse)
def update_session(
    session_id: str,
    data: SessionUpdate,
    db: Session = Depends(get_db)
):
    """Update session metadata"""
    manager = SessionManager(db)
    session = manager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Update title if provided
    if data.title is not None:
        manager.update_session_title(session_id, data.title)
    
    # Refresh session to get updated data
    session = manager.get_session(session_id)
    
    return SessionResponse(
        id=session.id,
        title=session.title,
        message_count=session.message_count,
        created_at=session.created_at.isoformat() if session.created_at else "",
        updated_at=session.updated_at.isoformat() if session.updated_at else "",
        last_message_at=session.last_message_at.isoformat() if session.last_message_at else None,
        context_strategy=session.context_strategy,
        max_context_messages=session.max_context_messages,
        is_archived=session.is_archived,
        is_temporary=session.is_temporary
    )


@router.delete("/{session_id}")
def delete_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Delete a session and all its messages"""
    manager = SessionManager(db)
    success = manager.delete_session(session_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {"message": "Session deleted successfully"}


@router.post("/{session_id}/archive")
def archive_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Archive a session (soft delete)"""
    manager = SessionManager(db)
    success = manager.archive_session(session_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {"message": "Session archived successfully"}


@router.get("/{session_id}/stats")
def get_session_stats(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get session statistics"""
    manager = SessionManager(db)
    stats = manager.get_session_stats(session_id)
    
    if not stats:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return stats


@router.get("/{session_id}/context")
def get_session_context(
    session_id: str,
    max_messages: int = 10,
    db: Session = Depends(get_db)
):
    """Get formatted conversation context for this session"""
    session_manager = SessionManager(db)
    context_manager = ContextManager(session_manager)
    
    context = context_manager.get_context_for_prompt(
        session_id=session_id,
        max_messages=max_messages
    )
    
    return context
