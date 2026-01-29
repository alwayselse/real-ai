from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from app.db.base import Base


class ProbeExecutionLog(Base):
    """
    Stores execution logs for multi-LLM probe analysis.
    
    Provides full transparency and auditability:
    - What prompt was sent
    - What the probe responded
    - How signals were extracted
    - Performance metrics
    """
    
    __tablename__ = "probe_execution_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Links to the master request
    request_id = Column(String, index=True, nullable=False)
    
    # Probe identification
    probe_name = Column(String, nullable=False)  # "claim_refinement", "assumption_detection", etc.
    model_used = Column(String, nullable=False)  # "@cf/meta/llama-3-8b-instruct"
    
    # Full audit trail
    prompt_sent = Column(Text, nullable=False)
    raw_response = Column(Text, nullable=False)
    
    # Metrics
    execution_time_ms = Column(Integer, nullable=False)
    signal_count = Column(Integer, default=0)
    
    # Summary
    reasoning_summary = Column(Text, nullable=True)
    
    # Structured signals (stored as JSON string)
    extracted_signals = Column(Text, nullable=True)
    
    # Status
    success = Column(String, nullable=False, default="true")  # "true" or "false"
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
