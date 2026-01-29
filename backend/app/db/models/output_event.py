from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from app.db.base import Base


class OutputEvent(Base):
    __tablename__ = "output_events"

    id = Column(Integer, primary_key=True, index=True)

    project_id = Column(Integer, index=True, nullable=False)
    model = Column(String, nullable=False)
    domain = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
