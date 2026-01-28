from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.sql import func

from app.db.base import Base


class UserMemory(Base):
    __tablename__ = "user_memory"

    id = Column(String, primary_key=True)
    key = Column(String, nullable=False)
    value = Column(Text, nullable=False)

    approved = Column(Boolean, default=False)
    source = Column(String, default="user")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
