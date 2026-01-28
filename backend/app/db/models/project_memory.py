from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func

from app.db.base import Base


class ProjectMemory(Base):
    """
    Durable, user-approved memory scoped to a project.
    """

    __tablename__ = "project_memory"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)


    project_id = Column(String, nullable=False, index=True)

    key = Column(String, nullable=False)
    value = Column(Text, nullable=False)

    approved = Column(Boolean, default=False)

    source = Column(String, default="user")
    confidence = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
