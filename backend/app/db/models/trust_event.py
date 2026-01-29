

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.db.base import Base

class TrustEvent(Base):
    __tablename__ = "trust_events"

    id = Column(Integer, primary_key=True, autoincrement=True)

    model_name = Column(String, nullable=False)
    domain = Column(String, nullable=False)

    error_type = Column(String, nullable=False)
    signal_source = Column(String, nullable=False)

    request_id = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
