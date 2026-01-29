"""
LLM Adapter

Backwards-compatible wrapper around the new provider system.
Legacy code can still use call_llm_raw() without changes.
"""

from app.services.llm_providers.registry import llm_registry
import asyncio


def call_llm_raw(
    prompt: str,
    model: str = "gemini-1.5-flash",
    provider: str = "gemini"
) -> str:
    """
    Raw LLM call (backwards compatible).
    
    Defaults to Gemini for legacy compatibility.
    Use llm_registry.generate() directly for async/await support.
    """
    
    # Run async function in sync context for backwards compatibility
    response = asyncio.run(
        llm_registry.generate(
            prompt=prompt,
            model_id=model,
            provider_name=provider,
            temperature=0.3,
        )
    )
    
    if not response.success:
        raise RuntimeError(f"LLM error: {response.error}")
    
    if not response.text:
        raise RuntimeError("LLM returned empty response")
    
    return response.text


async def call_llm_async(
    prompt: str,
    model: str = "gemini-1.5-flash",
    provider: str = None,
    **kwargs
):
    """
    Async LLM call using the provider registry.
    
    Args:
        prompt: Input text
        model: Model ID (provider auto-detected if not specified)
        provider: Optional provider name
        **kwargs: Additional parameters (temperature, max_tokens, etc.)
    
    Returns:
        LLMResponse object with full details
    """
    return await llm_registry.generate(
        prompt=prompt,
        model_id=model,
        provider_name=provider,
        **kwargs
    )
