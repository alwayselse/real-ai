"""
Model pricing configuration for cost calculation.

Prices are in USD per 1 million tokens (unless specified otherwise).
Updated: January 2026
"""

from typing import Optional, Dict


# ============================================================================
# Model Pricing Tables (USD per 1M tokens)
# ============================================================================

CLOUDFLARE_PRICING = {
    # Cloudflare charges per request, not per token
    # Free tier: 10,000 requests/day
    # Paid: $0.011 per 1,000 requests = $11 per 1M requests
    
    # Primary models - High parameter count
    "@cf/openai/gpt-oss-120b": {
        "per_request": 0.000011,  # $0.011 per 1k requests
        "provider": "cloudflare"
    },
    "@cf/meta/llama-3.3-70b-instruct-fp8-fast": {
        "per_request": 0.000011,  # $0.011 per 1k requests
        "provider": "cloudflare"
    },
    "@cf/qwen/qwen3-30b-a3b-fp8": {
        "per_request": 0.000011,
        "provider": "cloudflare"
    },
    "@cf/mistralai/mistral-small-3.1-24b-instruct": {
        "per_request": 0.000011,
        "provider": "cloudflare"
    },
    "@cf/meta/llama-4-scout-17b-16e-instruct": {
        "per_request": 0.000011,
        "provider": "cloudflare"
    }
}

# Combined pricing table (Cloudflare only)
MODEL_PRICING = {**CLOUDFLARE_PRICING}


# ============================================================================
# Cost Calculation Functions
# ============================================================================

def calculate_cost(
    model_id: str,
    input_tokens: Optional[int] = None,
    output_tokens: Optional[int] = None,
    provider: Optional[str] = None
) -> Optional[float]:
    """
    Calculate estimated cost for a request in USD.
    
    Args:
        model_id: Model identifier (e.g., "gemini-3-flash-preview")
        input_tokens: Number of input tokens (prompt)
        output_tokens: Number of output tokens (response)
        provider: Provider name (gemini, cloudflare)
    
    Returns:
        Estimated cost in USD, or None if pricing unavailable
    """
    pricing = MODEL_PRICING.get(model_id)
    
    if not pricing:
        return None
    
    # Cloudflare: Per-request pricing
    if "per_request" in pricing:
        return pricing["per_request"]
    
    # Token-based pricing (Gemini)
    if input_tokens is None or output_tokens is None:
        return None
    
    input_cost = (input_tokens / 1_000_000) * pricing.get("input_per_1m", 0)
    output_cost = (output_tokens / 1_000_000) * pricing.get("output_per_1m", 0)
    
    return input_cost + output_cost


def get_model_pricing_info(model_id: str) -> Optional[Dict]:
    """Get pricing information for a model."""
    return MODEL_PRICING.get(model_id)


def get_all_pricing() -> Dict:
    """Get all model pricing information."""
    return MODEL_PRICING
