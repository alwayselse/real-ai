from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel


class LLMResponse(BaseModel):
    """Standardized response from any LLM provider."""
    text: str
    model: str
    provider: str
    execution_time_ms: int
    success: bool
    error: Optional[str] = None
    metadata: Dict[str, Any] = {}
    
    # Token usage (when available from provider)
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    total_tokens: Optional[int] = None


class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    
    All master LLMs must implement this interface.
    This ensures consistent behavior across providers.
    """
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Return the provider name (e.g., 'gemini', 'cloudflare')."""
        pass
    
    @abstractmethod
    def get_available_models(self) -> list[str]:
        """Return list of available model IDs from this provider."""
        pass
    
    @abstractmethod
    def get_model_display_name(self, model_id: str) -> str:
        """Return human-readable name for a model."""
        pass
    
    @abstractmethod
    async def generate(
        self,
        prompt: str,
        model: str,
        temperature: float = 0.3,
        max_tokens: int = 2048,
        **kwargs
    ) -> LLMResponse:
        """
        Generate text from the LLM.
        
        Args:
            prompt: The input prompt
            model: Model ID (provider-specific)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            **kwargs: Provider-specific parameters
            
        Returns:
            Standardized LLMResponse object
        """
        pass
    
    @abstractmethod
    def validate_api_key(self) -> bool:
        """Check if API key/credentials are configured."""
        pass
