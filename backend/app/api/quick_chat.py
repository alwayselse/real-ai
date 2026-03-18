"""
Quick Chat / Temporary Chat / Focus Lock Mode

Pure LLM interaction with ZERO logging:
- No database writes
- No conversation logs  
- No analytics tracking
- No probe execution
- No confidence scoring
- No memory storage

Just raw AI model access.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.llm_providers.registry import llm_registry


router = APIRouter(prefix="/quick-chat", tags=["quick-chat"])


class QuickChatRequest(BaseModel):
    """Request for temporary chat with no logging."""
    prompt: str
    model_id: str = "@cf/meta/llama-3.3-70b-instruct-fp8-fast"
    temperature: float = 0.7
    max_tokens: int = 500


class QuickChatResponse(BaseModel):
    """Response from temporary chat - no logging, no tracking."""
    answer: str
    model_id: str
    execution_time_ms: int
    temporary: bool = True


@router.post("/send", response_model=QuickChatResponse)
async def quick_chat(request: QuickChatRequest):
    """
    Send a message in temporary/focus lock mode.
    
    ZERO LOGGING - Completely private:
    - ❌ No database writes
    - ❌ No conversation tracking
    - ❌ No analytics or metrics
    - ❌ No probes or trust scoring
    - ❌ No memory storage
    
    ✓ Just pure LLM interaction
    """
    
    # Direct LLM call - bypasses all analysis and logging
    response = await llm_registry.generate(
        prompt=request.prompt,
        model_id=request.model_id,
        provider_name=None,  # Auto-detect from model_id
        temperature=request.temperature,
        max_tokens=request.max_tokens
    )
    
    if not response.success:
        raise HTTPException(
            status_code=500,
            detail=f"LLM generation failed: {response.error}"
        )
    
    # Return raw response - no processing, no storage
    return QuickChatResponse(
        answer=response.text,
        model_id=request.model_id,
        execution_time_ms=response.execution_time_ms,
        temporary=True
    )


@router.get("/models")
def list_temporary_chat_models():
    """
    List models available for temporary/focus lock chat.
    
    Returns all available models for stateless interaction.
    """
    models = llm_registry.get_all_available_models()
    
    available_models = [
        {
            "model_id": m.model_id,
            "display_name": m.display_name,
            "provider": m.provider
        }
        for m in models
        if m.is_available
    ]
    
    return {
        "models": available_models,
        "total": len(available_models),
        "mode": "temporary"
    }
