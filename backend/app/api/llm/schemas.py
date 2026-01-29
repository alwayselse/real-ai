from pydantic import BaseModel
from typing import Optional


class ModelSelectionRequest(BaseModel):
    """Request to select a specific model."""
    model_id: str
    provider: Optional[str] = None  # Auto-detected if not provided


class GenerateRequest(BaseModel):
    """Request to generate text from master LLM."""
    prompt: str
    model_id: str = "gemini-1.5-flash"
    provider: Optional[str] = None
    temperature: float = 0.3
    max_tokens: int = 2048
    
    # Optional context parameters
    project_id: Optional[int] = None
    session_id: Optional[str] = None
    domain: Optional[str] = None


class GenerateResponse(BaseModel):
    """Response from master LLM generation."""
    text: str
    model: str
    provider: str
    execution_time_ms: int
    success: bool
    error: Optional[str] = None
