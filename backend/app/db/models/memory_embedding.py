from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from app.db.base import Base


class MemoryEmbedding(Base):
    __tablename__ = "memory_embedding"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Which memory this embedding belongs to
    memory_type = Column(String, nullable=False)  # "user" | "project"
    memory_id = Column(Integer, nullable=False)

    # Embedding metadata
    embedding_model = Column(String, nullable=False)

    # Placeholder for vector storage (added later)
    embedding = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
