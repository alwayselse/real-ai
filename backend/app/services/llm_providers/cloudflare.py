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
    
    # Available models - Top 5 by parameter count
    MODELS = {
        "@cf/openai/gpt-oss-120b": "GPT OSS 120B (Largest)",
        "@cf/meta/llama-3.3-70b-instruct-fp8-fast": "Llama 3.3 70B Instruct (Fastest)",
        "@cf/qwen/qwen3-30b-a3b-fp8": "Qwen 3 30B (High Performance)",
        "@cf/mistralai/mistral-small-3.1-24b-instruct": "Mistral Small 3.1 24B Instruct",
        "@cf/meta/llama-4-scout-17b-16e-instruct": "Llama 4 Scout 17B Multimodal",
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
                    
                    # Handle multiple Cloudflare response formats (GPT OSS 120B uses different format)
                    result_text = ""
                    
                    if "result" in data:
                        result = data["result"]
                        if isinstance(result, dict):
                            # Method 1: OpenAI format - {"result": {"choices": [{"message": {"content": "text"}}]}}
                            if "choices" in result and len(result["choices"]) > 0:
                                message = result["choices"][0].get("message", {})
                                result_text = message.get("content", "")
                            
                            # Method 2: Standard format - {"result": {"response": "text"}}
                            if not result_text:
                                result_text = result.get("response") or result.get("text", "")
                        elif isinstance(result, list) and len(result) > 0:
                            # Method 3: Array format - {"result": [{"response": "text"}]}
                            result_text = result[0].get("response") or result[0].get("text", "")
                        elif isinstance(result, str):
                            # Method 4: Direct string - {"result": "text"}
                            result_text = result
                    
                    # Fallback: {"response": "text"} or {"text": "text"}
                    if not result_text:
                        result_text = data.get("response") or data.get("text", "")
                    
                    # Cloudflare doesn't return token counts, estimate based on text length
                    # Rough estimate: ~4 chars per token (industry standard)
                    input_tokens = len(prompt) // 4 if prompt else None
                    output_tokens = len(result_text) // 4 if result_text else None
                    total_tokens = (input_tokens or 0) + (output_tokens or 0)
                    
                    return LLMResponse(
                        text=result_text,
                        model=model,
                        provider=self.PROVIDER_NAME,
                        execution_time_ms=execution_time_ms,
                        success=True,
                        input_tokens=input_tokens,
                        output_tokens=output_tokens,
                        total_tokens=total_tokens if total_tokens > 0 else None,
                        metadata={
                            "finish_reason": "stop",
                            "token_estimate": True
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
