"""
Analysis API Module

Provides HTTP endpoints for LLM generation with hallucination analysis.
"""
from app.api.analysis.router import router

__all__ = ["router"]
