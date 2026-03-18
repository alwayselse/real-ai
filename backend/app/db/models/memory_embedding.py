from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector

from app.db.base import Base


class MemoryEmbedding(Base):
    __tablename__ = "memory_embedding"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Session chat specific fields
    session_id = Column(String, nullable=True, index=True)
    turn_number = Column(Integer, nullable=True)
    conversation_id = Column(String, nullable=True)  # Links to conversation_logs.request_id

    # Which memory this embedding belongs to
    memory_type = Column(String, nullable=False)  # "session_chat" | "user" | "project"
    memory_id = Column(Integer, nullable=True)

    # Content
    content_text = Column(Text, nullable=True)  # User query + AI answer

    # Embedding metadata
    embedding_model = Column(String, nullable=False)

    # Vector storage (768-dimensional for Cloudflare @cf/baai/bge-base-en-v1.5)
    embedding = Column(Vector(768), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
