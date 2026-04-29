from __future__ import annotations

import json
from functools import lru_cache
from typing import Any, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _coerce_bool(value: Any) -> bool:
    """Accept common deployment strings like 'release' for boolean fields."""
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    if isinstance(value, (int, float)):
        return bool(value)

    text = str(value).strip().lower()
    if text in {"1", "true", "yes", "on", "debug", "development", "dev"}:
        return True
    if text in {"0", "false", "no", "off", "release", "prod", "production"}:
        return False
    raise ValueError(f"Cannot parse boolean value from {value!r}")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # App
    APP_NAME: str = "Omnix Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Server
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    WORKERS: int = 1

    # Database
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./omnix.db"
    SQLALCHEMY_ECHO: bool = False

    # Redis / Celery
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_CACHE_EXPIRE: int = 3600
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    # API keys
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    GOOGLE_MAPS_API_KEY: str = ""
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = ""
    STRIPE_API_KEY: str = ""

    # Agent
    AGENT_MODEL: str = "gpt-4"
    MODEL_NAME: str = "gpt-4o-mini"
    AGENT_TEMPERATURE: float = 0.7
    MAX_ITERATIONS: int = 10

    # Security
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    ALLOWED_ORIGINS: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        ]
    )

    # Logging / Monitoring / Rate limiting
    LOG_LEVEL: str = "INFO"
    SENTRY_DSN: Optional[str] = None
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60

    @property
    def CORS_ORIGINS(self) -> list[str]:
        """Compatibility alias for modules that expect CORS_ORIGINS."""
        return self.ALLOWED_ORIGINS

    @field_validator("DEBUG", "SQLALCHEMY_ECHO", "RATE_LIMIT_ENABLED", mode="before")
    @classmethod
    def parse_bool_fields(cls, value: Any) -> bool:
        return _coerce_bool(value)

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        if isinstance(value, str):
            text = value.strip()
            if not text:
                return []
            if text.startswith("["):
                parsed = json.loads(text)
                if not isinstance(parsed, list):
                    raise ValueError("ALLOWED_ORIGINS JSON must be a list")
                return [str(item).strip() for item in parsed if str(item).strip()]
            return [item.strip() for item in text.split(",") if item.strip()]
        raise ValueError("ALLOWED_ORIGINS must be a list or string")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()


settings = get_settings()
