from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.sql import func

from app.db.base import Base


class PromptMode(Base):
    """
    Chat-scoped behavior controller.
    Controls HOW the model responds, never WHAT is true.
    """

    __tablename__ = "prompt_mode"

    id = Column(String, primary_key=True)

    session_id = Column(String, nullable=False, index=True)

    content = Column(Text, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
