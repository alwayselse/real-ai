from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.sql import func

from app.db.base import Base


class SessionMemory(Base):
    """
    Ephemeral, auto-managed memory for a single session.
    Never durable. Never user-approved.
    """

    __tablename__ = "session_memory"

    id = Column(String, primary_key=True)

    session_id = Column(String, nullable=False, index=True)

    key = Column(String, nullable=False)
    value = Column(Text, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
