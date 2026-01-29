import time
import aiohttp

from app.core.config import settings
from .base import BaseLLMProvider, LLMResponse


class CloudflareProvider(BaseLLMProvider):
    """
    Cloudflare Workers AI LLM provider.
    
    Provides access to multiple open-source models via CF's serverless inference.
    """
    
    PROVIDER_NAME = "cloudflare"
    
    BASE_URL = "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
    
    # Available models with human-readable names
    MODELS = {
        "@cf/meta/llama-3.1-8b-instruct": "Llama 3.1 8B (Fast)",
        "@cf/meta/llama-3-8b-instruct": "Llama 3 8B",
        "@cf/mistral/mistral-7b-instruct-v0.1": "Mistral 7B Instruct",
        "@cf/qwen/qwen1.5-7b-chat-awq": "Qwen 1.5 7B Chat",
        "@cf/microsoft/phi-2": "Phi-2 (Compact)",
    }
    
    def get_provider_name(self) -> str:
        return self.PROVIDER_NAME
    
    def get_available_models(self) -> list[str]:
        return list(self.MODELS.keys())
    
    def get_model_display_name(self, model_id: str) -> str:
        return self.MODELS.get(model_id, model_id)
    
    def validate_api_key(self) -> bool:
        return (
            settings.CLOUDFLARE_ACCOUNT_ID is not None and
            settings.CLOUDFLARE_API_TOKEN is not None
        )
    
    def _get_url(self, model: str) -> str:
        return self.BASE_URL.format(
            account_id=settings.CLOUDFLARE_ACCOUNT_ID,
            model=model
        )
    
    def _get_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {settings.CLOUDFLARE_API_TOKEN}",
            "Content-Type": "application/json"
        }
    
    async def generate(
        self,
        prompt: str,
        model: str = "@cf/meta/llama-3.1-8b-instruct",
        temperature: float = 0.3,
        max_tokens: int = 2048,
        **kwargs
    ) -> LLMResponse:
        """
        Generate text using Cloudflare Workers AI.
        """
        
        if not self.validate_api_key():
            return LLMResponse(
                text="",
                model=model,
                provider=self.PROVIDER_NAME,
                execution_time_ms=0,
                success=False,
                error="Cloudflare credentials not configured"
            )
        
        url = self._get_url(model)
        headers = self._get_headers()
        
        payload = {
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        start_time = time.time()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    execution_time_ms = int((time.time() - start_time) * 1000)
                    
                    if response.status != 200:
                        error_text = await response.text()
                        return LLMResponse(
                            text="",
                            model=model,
                            provider=self.PROVIDER_NAME,
                            execution_time_ms=execution_time_ms,
                            success=False,
                            error=f"HTTP {response.status}: {error_text}"
                        )
                    
                    data = await response.json()
                    result_text = data.get("result", {}).get("response", "")
                    
                    return LLMResponse(
                        text=result_text,
                        model=model,
                        provider=self.PROVIDER_NAME,
                        execution_time_ms=execution_time_ms,
                        success=True,
                        metadata={
                            "finish_reason": "stop"
                        }
                    )
        
        except aiohttp.ClientError as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            return LLMResponse(
                text="",
                model=model,
                provider=self.PROVIDER_NAME,
                execution_time_ms=execution_time_ms,
                success=False,
                error=f"Network error: {str(e)}"
            )
        
        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            return LLMResponse(
                text="",
                model=model,
                provider=self.PROVIDER_NAME,
                execution_time_ms=execution_time_ms,
                success=False,
                error=f"Unexpected error: {str(e)}"
            )
