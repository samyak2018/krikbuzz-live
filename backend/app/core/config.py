from pathlib import Path
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    APP_NAME: str = "Krikbuzz Live"
    APP_ENV: str = "development"
    DEBUG: bool = False

    # Database configuration
    DATABASE_URL: str

    # Authentication configuration
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # =================================================
    # AI CONFIGURATION
    # =================================================

    GROQ_API_KEY: str = ""

    # Default model
    GROQ_MODEL: str = "openai/gpt-oss-20b"

    # Dedicated models
    GROQ_COMMENTARY_MODEL: str = "qwen/qwen3.8-27b"

    GROQ_ASK_MODEL: str = "openai/gpt-oss-120b"

    GROQ_MODERATION_MODEL: str = (
        "openai/gpt-oss-safeguard-20b"
    )

    GROQ_SUMMARY_MODEL: str = "openai/gpt-oss-20b"

    GROQ_TRANSCRIPTION_MODEL: str = (
        "whisper-large-v3-turbo"
    )

    # AI runtime configuration
    AI_TIMEOUT_SECONDS: float = 20.0
    AI_MAX_RETRIES: int = 0

    # Feature flags
    AI_COMMENTARY_ENABLED: bool = False

    # Circuit breaker fallback duration
    AI_RATE_LIMIT_COOLDOWN_SECONDS: float = 60.0

    # =================================================
    # REDIS CONFIGURATION
    # =================================================

    REDIS_ENABLED: bool = False
    REDIS_URL: str = ""
    REDIS_CHANNEL: str = "krikbuzz:events"
    REDIS_TIMEOUT_SECONDS: float = 5.0

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()