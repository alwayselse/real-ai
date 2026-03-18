"""
Project model for organizing sessions and memories
"""
from sqlalchemy import Column, String, Integer, DateTime, Text
from datetime import datetime

from app.db.base import Base


class Project(Base):
    """
    Represents a project that groups sessions and memories together
    """
    __tablename__ = "projects"

    id = Column(String, primary_key=True)  # UUID format
    name = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Stats (denormalized for performance)
    session_count = Column(Integer, default=0)
    memory_count = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Project(id={self.id}, name={self.name}, sessions={self.session_count})>"
