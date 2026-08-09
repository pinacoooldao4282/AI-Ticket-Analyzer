from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os

class Settings(BaseSettings):
    """Application Settings loaded from environment variables or .env file."""
    app_name: str = "AI Support Ticket Analyzer"
    environment: str = "development"
    debug: bool = True
    database_url: str = "sqlite:///./tickets.db"
    
    # AI Config
    ai_mode: str = "heuristic"  # 'heuristic' or 'openai'
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance to avoid repeated file reads."""
    return Settings()

