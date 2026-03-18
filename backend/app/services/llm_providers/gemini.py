import time
from google import genai
from google.genai import types

from app.core.config import settings
from .base import BaseLLMProvider, LLMResponse


class GeminiProvider(BaseLLMProvider):
    """
    Google Gemini LLM provider.
    
    Supports Gemini 2.0 Flash and other Gemini models.
    """
    
    PROVIDER_NAME = "gemini"
    
    MODELS = {
        "gemini-3-flash-preview": "Gemini 3 Flash Preview",
    }
    
    def get_provider_name(self) -> str:
        return self.PROVIDER_NAME
    
    def get_available_models(self) -> list[str]:
        return list(self.MODELS.keys())
    
    def get_model_display_name(self, model_id: str) -> str:
        return self.MODELS.get(model_id, model_id)
    
    def validate_api_key(self) -> bool:
        return settings.GEMINI_API_KEY is not None
    
    async def generate(
        self,
        prompt: str,
        model: str = "gemini-3-flash-preview",
        temperature: float = 0.3,
        max_tokens: int = 2048,
        **kwargs
    ) -> LLMResponse:
        """
        Generate text using Google Gemini.
        """
        
        if not self.validate_api_key():
            return LLMResponse(
                text="",
                model=model,
                provider=self.PROVIDER_NAME,
                execution_time_ms=0,
                success=False,
                error="GEMINI_API_KEY not configured"
            )
        
        start_time = time.time()
        
        try:
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                ),
            )
            
            execution_time_ms = int((time.time() - start_time) * 1000)
            
            if not response.text:
                return LLMResponse(
                    text="",
                    model=model,
                    provider=self.PROVIDER_NAME,
                    execution_time_ms=execution_time_ms,
                    success=False,
                    error="Empty response from Gemini"
                )
            
            # Extract token usage from Gemini response
            input_tokens = None
            output_tokens = None
            total_tokens = None
            
            try:
                if hasattr(response, 'usage_metadata'):
                    usage = response.usage_metadata
                    input_tokens = getattr(usage, 'prompt_token_count', None)
                    output_tokens = getattr(usage, 'candidates_token_count', None)
                    total_tokens = getattr(usage, 'total_token_count', None)
            except Exception:
                pass  # Token info not critical
            
            return LLMResponse(
                text=response.text,
                model=model,
                provider=self.PROVIDER_NAME,
                execution_time_ms=execution_time_ms,
                success=True,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                metadata={
                    "finish_reason": "stop"
                }
            )
        
        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            return LLMResponse(
                text="",
                model=model,
                provider=self.PROVIDER_NAME,
                execution_time_ms=execution_time_ms,
                success=False,
                error=f"Gemini error: {str(e)}"
            )
