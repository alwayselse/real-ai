from pydantic_settings import BaseSettings



class Settings(BaseSettings):
    APP_NAME: str = "Real-AI"
    GEMINI_API_KEY: str | None = None

    # Cloudflare Workers AI
    CLOUDFLARE_ACCOUNT_ID: str | None = None
    CLOUDFLARE_API_TOKEN: str | None = None

    # DB
    DATABASE_URL: str = "sqlite:///./real_ai.db"

    class Config:
        env_file = ".env"


settings = Settings()
