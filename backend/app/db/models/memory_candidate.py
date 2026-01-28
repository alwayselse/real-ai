from sqlalchemy import Column, Integer, Text, Boolean, String, DateTime
from sqlalchemy.sql import func

from app.db.base import Base


class MemoryCandidate(Base):
    __tablename__ = "memory_candidates"

    id = Column(Integer, primary_key=True, index=True)

    project_id = Column(Integer, index=True, nullable=False)

    content = Column(Text, nullable=False)
    scope = Column(String, nullable=False)  # "user" | "project"

    source_claim = Column(Text, nullable=False)

    approved = Column(Boolean, default=False, nullable=False)
    rejected = Column(Boolean, default=False, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
