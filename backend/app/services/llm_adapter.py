from google import genai
from google.genai import types

from app.core.config import settings


def call_llm_raw(prompt: str) -> str:
    """
    Raw Gemini call using the stable google-genai SDK.
    No memory. No verification. No retries.
    """

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY not set")

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    response = client.models.generate_content(
        model="gemini-3-flash-preview",  # ✅ stable + always available
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.3,
        ),
    )

    if not response.text:
        raise RuntimeError("LLM returned empty response")

    return response.text
