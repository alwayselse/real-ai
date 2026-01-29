from typing import Dict, Optional, List
from pydantic import BaseModel

from .base import BaseLLMProvider, LLMResponse
from .gemini import GeminiProvider
from .cloudflare import CloudflareProvider


class ModelInfo(BaseModel):
    """Information about an available model."""
    model_id: str
    display_name: str
    provider: str
    is_available: bool


class ProviderRegistry:
    """
    Central registry for all LLM providers.
    
    Manages provider selection and model routing.
    """
    
    def __init__(self):
        self._providers: Dict[str, BaseLLMProvider] = {}
        self._register_default_providers()
    
    def _register_default_providers(self):
        """Register built-in providers."""
        self.register_provider(GeminiProvider())
        self.register_provider(CloudflareProvider())
    
    def register_provider(self, provider: BaseLLMProvider):
        """Add a provider to the registry."""
        provider_name = provider.get_provider_name()
        self._providers[provider_name] = provider
    
    def get_provider(self, provider_name: str) -> Optional[BaseLLMProvider]:
        """Get a provider by name."""
        return self._providers.get(provider_name)
    
    def list_providers(self) -> List[str]:
        """List all registered provider names."""
        return list(self._providers.keys())
    
    def get_all_available_models(self) -> List[ModelInfo]:
        """
        Get all available models from all providers.
        
        Returns models with their availability status based on API key configuration.
        """
        models = []
        
        for provider_name, provider in self._providers.items():
            is_available = provider.validate_api_key()
            
            for model_id in provider.get_available_models():
                models.append(
                    ModelInfo(
                        model_id=model_id,
                        display_name=provider.get_model_display_name(model_id),
                        provider=provider_name,
                        is_available=is_available
                    )
                )
        
        return models
    
    def get_provider_for_model(self, model_id: str) -> Optional[BaseLLMProvider]:
        """
        Find which provider owns a given model ID.
        
        This allows users to just specify model_id without provider name.
        """
        for provider in self._providers.values():
            if model_id in provider.get_available_models():
                return provider
        
        return None
    
    async def generate(
        self,
        prompt: str,
        model_id: str,
        provider_name: Optional[str] = None,
        **kwargs
    ) -> LLMResponse:
        """
        Generate text using specified model.
        
        Args:
            prompt: Input prompt
            model_id: Model identifier
            provider_name: Optional provider name (auto-detected if not provided)
            **kwargs: Additional parameters passed to provider
            
        Returns:
            LLMResponse with generated text
        """
        
        # Auto-detect provider if not specified
        if provider_name is None:
            provider = self.get_provider_for_model(model_id)
            if provider is None:
                return LLMResponse(
                    text="",
                    model=model_id,
                    provider="unknown",
                    execution_time_ms=0,
                    success=False,
                    error=f"No provider found for model: {model_id}"
                )
        else:
            provider = self.get_provider(provider_name)
            if provider is None:
                return LLMResponse(
                    text="",
                    model=model_id,
                    provider=provider_name,
                    execution_time_ms=0,
                    success=False,
                    error=f"Provider not found: {provider_name}"
                )
        
        # Validate provider has API key
        if not provider.validate_api_key():
            return LLMResponse(
                text="",
                model=model_id,
                provider=provider.get_provider_name(),
                execution_time_ms=0,
                success=False,
                error=f"Provider {provider.get_provider_name()} not configured (missing API key)"
            )
        
        # Generate text
        return await provider.generate(
            prompt=prompt,
            model=model_id,
            **kwargs
        )


# Global registry instance
llm_registry = ProviderRegistry()
