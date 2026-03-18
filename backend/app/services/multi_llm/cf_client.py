import aiohttp
import time
from typing import Dict, Any, Optional

from app.core.config import settings


class CloudflareClient:
    """
    Async client for Cloudflare Workers AI.
    
    Handles API communication with CF's serverless LLM inference.
    """
    
    BASE_URL = "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
    
    def __init__(self):
        if not settings.CLOUDFLARE_ACCOUNT_ID:
            raise RuntimeError("CLOUDFLARE_ACCOUNT_ID not set in .env")
        if not settings.CLOUDFLARE_API_TOKEN:
            raise RuntimeError("CLOUDFLARE_API_TOKEN not set in .env")
        
        self.account_id = settings.CLOUDFLARE_ACCOUNT_ID
        self.api_token = settings.CLOUDFLARE_API_TOKEN
    
    def _get_url(self, model: str) -> str:
        """Build the full API URL for a model."""
        return self.BASE_URL.format(
            account_id=self.account_id,
            model=model
        )
    
    def _get_headers(self) -> Dict[str, str]:
        """Build request headers with auth."""
        return {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
    
    async def generate(
        self,
        model: str,
        prompt: str,
        max_tokens: int = 512,
        temperature: float = 0.3,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Call a Cloudflare Workers AI model.
        
        Returns:
            {
                "response": str,        # Generated text
                "execution_time_ms": int,
                "success": bool,
                "error": str | None
            }
        """
        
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
                    timeout=aiohttp.ClientTimeout(total=timeout)
                ) as response:
                    
                    execution_time_ms = int((time.time() - start_time) * 1000)
                    
                    if response.status != 200:
                        error_text = await response.text()
                        return {
                            "response": "",
                            "execution_time_ms": execution_time_ms,
                            "success": False,
                            "error": f"HTTP {response.status}: {error_text}"
                        }
                    
                    data = await response.json()
                    
                    # Handle multiple CF Workers AI response formats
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
                    
                    return {
                        "response": result_text,
                        "execution_time_ms": execution_time_ms,
                        "success": True,
                        "error": None
                    }
        
        except aiohttp.ClientError as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            return {
                "response": "",
                "execution_time_ms": execution_time_ms,
                "success": False,
                "error": f"Network error: {str(e)}"
            }
        
        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            return {
                "response": "",
                "execution_time_ms": execution_time_ms,
                "success": False,
                "error": f"Unexpected error: {str(e)}"
            }


# Singleton instance
cf_client = CloudflareClient()
