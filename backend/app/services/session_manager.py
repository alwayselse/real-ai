"""
Session Manager Service
Handles chat session lifecycle: create, load, update, delete
"""
from typing import List, Optional, Dict
from datetime import datetime
from sqlalchemy import select, update, delete, func, desc
from sqlalchemy.orm import Session

from app.db.models.chat_session import ChatSession
from app.db.models.conversation_log import ConversationLog


class SessionManager:
    """Manages chat sessions and their metadata"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_session(
        self, 
        title: str = "New Conversation",
        is_temporary: bool = False,
        context_strategy: str = "rolling",
        max_context_messages: int = 10,
        session_id: str = None
    ) -> ChatSession:
        """Create a new chat session"""
        session = ChatSession(
            title=title,
            is_temporary=is_temporary,
            context_strategy=context_strategy,
            max_context_messages=max_context_messages
        )
        if session_id:
            session.id = session_id
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get a session by ID"""
        return self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
    
    def list_sessions(
        self, 
        limit: int = 50, 
        include_archived: bool = False,
        include_temporary: bool = False
    ) -> List[ChatSession]:
        """List sessions ordered by most recent activity"""
        query = self.db.query(ChatSession)
        
        if not include_archived:
            query = query.filter(ChatSession.is_archived == False)
        
        if not include_temporary:
            query = query.filter(ChatSession.is_temporary == False)
        
        query = query.order_by(desc(ChatSession.updated_at)).limit(limit)
        
        return query.all()
    
    def update_session_title(self, session_id: str, title: str) -> bool:
        """Update session title"""
        result = self.db.execute(
            update(ChatSession)
            .where(ChatSession.id == session_id)
            .values(title=title, updated_at=datetime.utcnow())
        )
        self.db.commit()
        return result.rowcount > 0
    
    def increment_message_count(self, session_id: str) -> bool:
        """Increment message count and update last_message_at"""
        result = self.db.execute(
            update(ChatSession)
            .where(ChatSession.id == session_id)
            .values(
                message_count=ChatSession.message_count + 1,
                last_message_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
        )
        self.db.commit()
        return result.rowcount > 0
    
    def archive_session(self, session_id: str) -> bool:
        """Archive a session (soft delete)"""
        result = self.db.execute(
            update(ChatSession)
            .where(ChatSession.id == session_id)
            .values(is_archived=True, updated_at=datetime.utcnow())
        )
        self.db.commit()
        return result.rowcount > 0
    
    def delete_session(self, session_id: str) -> bool:
        """Permanently delete a session and all its messages"""
        # Delete conversation logs first
        self.db.execute(
            delete(ConversationLog)
            .where(ConversationLog.session_id == session_id)
        )
        
        # Delete the session
        result = self.db.execute(
            delete(ChatSession)
            .where(ChatSession.id == session_id)
        )
        
        self.db.commit()
        return result.rowcount > 0
    
    def get_session_messages(
        self, 
        session_id: str, 
        limit: Optional[int] = None
    ) -> List[ConversationLog]:
        """Get all messages for a session, ordered by turn number"""
        query = self.db.query(ConversationLog).filter(
            ConversationLog.session_id == session_id
        ).order_by(ConversationLog.turn_number.asc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    def get_recent_messages(
        self, 
        session_id: str, 
        count: int = 5
    ) -> List[ConversationLog]:
        """Get the N most recent messages from a session"""
        messages = self.db.query(ConversationLog).filter(
            ConversationLog.session_id == session_id
        ).order_by(desc(ConversationLog.turn_number)).limit(count).all()
        
        return list(reversed(messages))  # Return in chronological order
    
    def get_next_turn_number(self, session_id: str) -> int:
        """Get the next turn number for a session"""
        max_turn = self.db.query(func.max(ConversationLog.turn_number)).filter(
            ConversationLog.session_id == session_id
        ).scalar()
        return (max_turn or 0) + 1
    
    def auto_generate_title(self, session_id: str) -> Optional[str]:
        """Auto-generate session title from first message"""
        messages = self.get_session_messages(session_id, limit=1)
        
        if not messages:
            return None
        
        first_query = messages[0].user_query
        # Take first 50 chars or up to first newline
        title = first_query.split('\n')[0][:50]
        if len(first_query) > 50:
            title += "..."
        
        self.update_session_title(session_id, title)
        return title
    
    def get_session_stats(self, session_id: str) -> Dict:
        """Get statistics for a session"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        # Get average confidence score
        avg_confidence = self.db.query(func.avg(ConversationLog.confidence_score)).filter(
            ConversationLog.session_id == session_id
        ).scalar() or 0.0
        
        return {
            "session_id": session.id,
            "title": session.title,
            "message_count": session.message_count,
            "created_at": session.created_at.isoformat() if session.created_at else None,
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
            "avg_confidence": round(avg_confidence, 2),
            "context_strategy": session.context_strategy,
            "is_archived": session.is_archived,
            "is_temporary": session.is_temporary
        }
