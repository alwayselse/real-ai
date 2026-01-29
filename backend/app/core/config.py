from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Priority:
    1. Environment variables
    2. .env file
    3. Default values
    """
    
    # Application
    APP_NAME: str = "Real-AI"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # LLM API Keys
    GEMINI_API_KEY: Optional[str] = None

    # Cloudflare Workers AI
    CLOUDFLARE_ACCOUNT_ID: Optional[str] = None
    CLOUDFLARE_API_TOKEN: Optional[str] = None

    # Database Configuration
    # PostgreSQL (Production & Development):
    #   postgresql://user:password@host:port/database
    # SQLite (Fallback):
    #   sqlite:///./real_ai.db
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/real_ai"
    
    # Database Pool Settings (PostgreSQL only)
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_ECHO: bool = False  # Set to True to see SQL queries in logs

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
