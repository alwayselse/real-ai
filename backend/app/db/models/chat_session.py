"""
Chat session model for persistent conversation history
"""
from sqlalchemy import Column, String, Integer, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from pgvector.sqlalchemy import Vector

from app.db.base import Base


class ChatSession(Base):
    """
    Represents a chat session (similar to ChatGPT conversations)
    Each session maintains its own conversation history
    """
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, default=lambda: f"session-{uuid.uuid4().hex[:16]}")
    title = Column(String(500), nullable=False, default="New Conversation")
    message_count = Column(Integer, default=0)
    
    # Link to project (optional)
    project_id = Column(String, nullable=True, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_message_at = Column(DateTime, nullable=True)
    
    # Context management strategy
    context_strategy = Column(String(50), default='rolling', nullable=False)  # rolling, summarize, hybrid
    max_context_messages = Column(Integer, default=10)  # Max messages to include in context
    
    # Session metadata
    is_archived = Column(Boolean, default=False)
    is_temporary = Column(Boolean, default=False)  # For temporary chat mode
    
    # Optional: Embedding of session summary for semantic search
    summary_embedding = Column(Vector(768), nullable=True)
    summary_text = Column(String(2000), nullable=True)

    def __repr__(self):
        return f"<ChatSession(id={self.id}, title={self.title}, messages={self.message_count})>"
