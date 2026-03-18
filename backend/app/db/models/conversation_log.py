from sqlalchemy import Column, Integer, String, Text, Float, DateTime
from sqlalchemy.sql import func

from app.db.base import Base


class ConversationLog(Base):
    """
    Central log of all AI interactions for analytics and research.
    Each row = one complete interaction (query → answer → analysis).
    
    Enables researchers and developers to:
    - Track all AI usage across projects
    - Analyze confidence trends
    - Compare model performance
    - Export data for external analysis
    """
    
    __tablename__ = "conversation_logs"
    
    # Primary Key
    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(String, unique=True, index=True, nullable=False)
    
    # User Context
    user_id = Column(String, nullable=True, index=True)  # Optional: track per user
    session_id = Column(String, nullable=True, index=True)
    project_id = Column(String, nullable=True, index=True)
    turn_number = Column(Integer, nullable=True)  # Message order within session
    
    # Model Selection
    model_id = Column(String, nullable=False, index=True)
    provider = Column(String, nullable=False)  # "gemini", "cloudflare"
    
    # User Input
    user_query = Column(Text, nullable=False)
    domain = Column(String, nullable=True)  # "tech", "general", etc.
    
    # LLM Response
    ai_answer = Column(Text, nullable=False)
    execution_time_ms = Column(Integer, nullable=False)
    
    # Analysis Results
    probes_enabled = Column(String, default="false")  # "true" or "false"
    confidence_score = Column(Float, nullable=True)  # 0.0 - 1.0
    
    # Signal Counts
    total_signals = Column(Integer, default=0)
    ambiguous_claims = Column(Integer, default=0)
    assumptions_detected = Column(Integer, default=0)
    counterexamples_found = Column(Integer, default=0)
    overconfidence_detected = Column(String, default="false")
    memory_grounded = Column(String, default="false")
    
    # Metadata
    temperature = Column(Float, nullable=True)
    max_tokens = Column(Integer, nullable=True)
    
    # Token Usage & Cost
    input_tokens = Column(Integer, nullable=True)  # Prompt tokens
    output_tokens = Column(Integer, nullable=True)  # Response tokens
    total_tokens = Column(Integer, nullable=True)  # input + output
    estimated_cost_usd = Column(Float, nullable=True)  # Cost in USD
    
    # User Interaction
    user_corrected = Column(String, default="false")  # Did user submit correction?
    user_rating = Column(Integer, nullable=True)  # 1-5 star rating (optional)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
