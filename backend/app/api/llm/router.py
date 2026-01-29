"""
LLM API Router

Provides endpoints for:
- Listing available models
- Selecting models
- Generating text from master LLM
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.services.llm_providers.registry import llm_registry
from app.services.prompt_assembly import assemble_prompt
from .schemas import GenerateRequest, GenerateResponse

router = APIRouter(prefix="/llm", tags=["llm"])


@router.get("/models")
def list_available_models():
    """
    List all available LLM models from all providers.
    
    Returns models with availability status based on API key configuration.
    """
    models = llm_registry.get_all_available_models()
    
    return {
        "models": [
            {
                "model_id": m.model_id,
                "display_name": m.display_name,
                "provider": m.provider,
                "is_available": m.is_available
            }
            for m in models
        ],
        "total": len(models),
        "available_count": sum(1 for m in models if m.is_available)
    }


@router.get("/providers")
def list_providers():
    """
    List all registered LLM providers.
    """
    providers = llm_registry.list_providers()
    
    provider_details = []
    for provider_name in providers:
        provider = llm_registry.get_provider(provider_name)
        provider_details.append({
            "name": provider_name,
            "is_configured": provider.validate_api_key(),
            "models": provider.get_available_models()
        })
    
    return {
        "providers": provider_details,
        "total": len(providers)
    }


@router.post("/generate", response_model=GenerateResponse)
async def generate_text(
    request: GenerateRequest,
    db: Session = Depends(get_db)
):
    """
    Generate text using selected master LLM.
    
    Optionally uses prompt assembly with memory and trust context.
    """
    
    # Assemble prompt with memory and trust context if session/project provided
    if request.session_id or request.project_id:
        final_prompt = assemble_prompt(
            db=db,
            user_query=request.prompt,
            project_id=str(request.project_id) if request.project_id else None,
            session_id=request.session_id,
            model_name=request.model_id,
            domain=request.domain
        )
    else:
        final_prompt = request.prompt
    
    # Generate using registry
    response = await llm_registry.generate(
        prompt=final_prompt,
        model_id=request.model_id,
        provider_name=request.provider,
        temperature=request.temperature,
        max_tokens=request.max_tokens
    )
    
    if not response.success:
        raise HTTPException(
            status_code=500,
            detail=f"LLM generation failed: {response.error}"
        )
    
    return GenerateResponse(
        text=response.text,
        model=response.model,
        provider=response.provider,
        execution_time_ms=response.execution_time_ms,
        success=response.success,
        error=response.error
    )


@router.get("/test/{provider_name}")
async def test_provider(provider_name: str):
    """
    Test a specific provider connection.
    """
    provider = llm_registry.get_provider(provider_name)
    
    if not provider:
        raise HTTPException(status_code=404, detail=f"Provider {provider_name} not found")
    
    if not provider.validate_api_key():
        return {
            "provider": provider_name,
            "status": "not_configured",
            "message": "API key not configured"
        }
    
    # Try a simple generation
    test_prompt = "Say 'Hello' and nothing else."
    models = provider.get_available_models()
    
    if not models:
        return {
            "provider": provider_name,
            "status": "no_models",
            "message": "No models available"
        }
    
    test_model = models[0]
    
    response = await provider.generate(
        prompt=test_prompt,
        model=test_model,
        temperature=0.1,
        max_tokens=50
    )
    
    return {
        "provider": provider_name,
        "model": test_model,
        "status": "success" if response.success else "error",
        "execution_time_ms": response.execution_time_ms,
        "response": response.text if response.success else None,
        "error": response.error
    }
