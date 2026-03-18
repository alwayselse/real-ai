"""
Embedding generation using Cloudflare Workers AI.
"""
from typing import List
import numpy as np
import aiohttp
import asyncio


class CloudflareEmbeddingGenerator:
    """Generate embeddings using Cloudflare Workers AI."""
    
    # Using BGE model - produces 768-dimensional embeddings
    DEFAULT_MODEL = "@cf/baai/bge-base-en-v1.5"
    EMBEDDING_DIM = 768
    
    def __init__(self, account_id: str, api_token: str, model: str = None):
        """
        Initialize Cloudflare embedding generator.
        
        Args:
            account_id: Cloudflare account ID
            api_token: Cloudflare API token
            model: Embedding model to use (default: @cf/baai/bge-base-en-v1.5)
        """
        self.account_id = account_id
        self.api_token = api_token
        self.model = model or self.DEFAULT_MODEL
        self.base_url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run"
    
    async def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for single text.
        
        Args:
            text: Text to embed
            
        Returns:
            768-dimensional embedding vector
        """
        if not text or not text.strip():
            # Return zero vector for empty text
            return [0.0] * self.EMBEDDING_DIM
        
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/{self.model}"
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            payload = {
                "text": [text]  # API expects list of texts
            }
            
            async with session.post(url, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Cloudflare embedding failed: {error_text}")
                
                result = await response.json()
                
                # Extract embedding from response
                # Response format: {"result": {"shape": [1, 768], "data": [[...]]}}
                if result.get("success") and "result" in result:
                    embeddings = result["result"]["data"]
                    if embeddings and len(embeddings) > 0:
                        return embeddings[0]
                
                raise Exception(f"Unexpected response format: {result}")
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of 768-dimensional embedding vectors
        """
        if not texts:
            return []
        
        # Cloudflare API accepts batches
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/{self.model}"
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            payload = {
                "text": texts
            }
            
            async with session.post(url, json=payload, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Cloudflare batch embedding failed: {error_text}")
                
                result = await response.json()
                
                if result.get("success") and "result" in result:
                    return result["result"]["data"]
                
                raise Exception(f"Unexpected response format: {result}")
    
    @staticmethod
    def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors.
        
        Args:
            vec1: First vector
            vec2: Second vector
            
        Returns:
            Similarity score between -1 and 1 (1 = identical)
        """
        v1 = np.array(vec1)
        v2 = np.array(vec2)
        
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(np.dot(v1, v2) / (norm1 * norm2))
