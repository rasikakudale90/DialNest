"""Environment-driven settings and fail-fast startup validation."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

AppEnv = Literal["local", "test", "development", "staging", "production"]


class Settings(BaseSettings):
    """Typed application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    # Application
    APP_ENV: AppEnv = "local"
    APP_NAME: str = "DialNest"
    APP_BASE_URL: str = "http://localhost:3000"
    API_BASE_URL: str = "http://localhost:8000"
    API_V1_PREFIX: str = "/api/v1"
    LOG_LEVEL: str = "INFO"
    CORS_ALLOWED_ORIGINS: str = "http://localhost:3000"

    # Database
    DATABASE_URL: str = "postgresql+psycopg://dialnest:dialnest_local_only@localhost:5432/dialnest"
    DATABASE_POOL_SIZE: int = Field(default=5, ge=1, le=50)
    DATABASE_MAX_OVERFLOW: int = Field(default=5, ge=0, le=50)

    # Identity / Auth
    AUTH_PROVIDER: Literal["supabase"] = "supabase"
    AUTH_ISSUER_URL: str = ""
    AUTH_JWKS_URL: str = ""
    AUTH_JWT_AUDIENCE: str = "authenticated"
    AUTH_JWT_SECRET: str = ""
    AUTH_ALLOW_LOCAL_HS256: bool = False

    # Private Storage
    STORAGE_PROVIDER: Literal["local", "s3", "supabase"] = "local"
    STORAGE_LOCAL_DIR: str = "./local_storage"
    STORAGE_ENDPOINT: str = ""
    STORAGE_REGION: str = "ap-south-1"
    STORAGE_BUCKET_PRIVATE: str = "dialnest-recordings"
    STORAGE_ACCESS_KEY_ID: str = ""
    STORAGE_SECRET_ACCESS_KEY: str = ""
    STORAGE_SIGNED_URL_TTL_SECONDS: int = Field(default=900, ge=60, le=3600)

    # Queue / Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    CELERY_AUTO_DISPATCH: bool = False
    WORKER_CONCURRENCY: int = Field(default=2, ge=1, le=32)

    # AI
    AI_PROVIDER: Literal["mock", "gemini"] = "mock"
    AI_API_KEY: str = ""
    AI_MODEL: str = "gemini-2.5-flash"
    AI_REQUEST_TIMEOUT_SECONDS: int = Field(default=60, ge=5, le=300)
    AI_MAX_AUDIO_MB: int = Field(default=50, ge=1, le=500)
    AI_MAX_AUDIO_SECONDS: int = Field(default=3600, ge=60, le=14400)

    # Notifications
    EMAIL_PROVIDER: Literal["console", "brevo"] = "console"
    EMAIL_API_KEY: str = ""
    EMAIL_FROM_ADDRESS: str = "noreply@example.com"
    EMAIL_FROM_NAME: str = "DialNest"
    PUSH_PROVIDER: Literal["disabled"] = "disabled"

    # Integrations / Webhooks
    TELEPHONY_WEBHOOK_SECRET: str = ""

    # Safeguards
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_DEFAULT_PER_MINUTE: int = Field(default=120, ge=5, le=10000)
    RATE_LIMIT_SENSITIVE_PER_MINUTE: int = Field(default=30, ge=2, le=5000)
    UPLOAD_MAX_BYTES: int = Field(default=52428800, ge=1024)

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def is_deployed_env(self) -> bool:
        return self.APP_ENV in {"staging", "production"}


def validate_startup_configuration(settings: Settings) -> None:
    """Fail fast on unsafe defaults or missing required production configuration.

    Never includes secret values in raised error messages.
    """
    errors: list[str] = []

    if not settings.DATABASE_URL.strip():
        errors.append("DATABASE_URL must be configured.")

    if settings.is_deployed_env:
        if "dialnest_local_only" in settings.DATABASE_URL or "localhost" in settings.DATABASE_URL:
            errors.append(
                "DATABASE_URL cannot point to local default credentials in deployed envs."
            )
        if not settings.AUTH_ISSUER_URL.strip():
            errors.append("AUTH_ISSUER_URL is required in staging/production.")
        if not settings.AUTH_JWKS_URL.strip() and not settings.AUTH_JWT_SECRET.strip():
            errors.append("AUTH_JWKS_URL (or AUTH_JWT_SECRET) is required in staging/production.")
        if settings.AUTH_ALLOW_LOCAL_HS256:
            errors.append("AUTH_ALLOW_LOCAL_HS256 must be false in staging/production.")
        if settings.STORAGE_PROVIDER == "local":
            errors.append("STORAGE_PROVIDER cannot be 'local' in staging/production.")
        if not settings.STORAGE_BUCKET_PRIVATE.strip():
            errors.append("STORAGE_BUCKET_PRIVATE is required in staging/production.")
        if (
            not settings.STORAGE_ACCESS_KEY_ID.strip()
            or not settings.STORAGE_SECRET_ACCESS_KEY.strip()
        ):
            errors.append("Storage credentials are required in staging/production.")
        if not settings.REDIS_URL.strip() or "localhost" in settings.REDIS_URL:
            errors.append("REDIS_URL must be configured for non-local environment.")
        if settings.AI_PROVIDER == "mock":
            errors.append("AI_PROVIDER cannot be 'mock' in staging/production.")
        if settings.AI_PROVIDER == "gemini" and not settings.AI_API_KEY.strip():
            errors.append("AI_API_KEY is required when AI_PROVIDER=gemini.")
        if settings.EMAIL_PROVIDER == "brevo" and not settings.EMAIL_API_KEY.strip():
            errors.append("EMAIL_API_KEY is required when EMAIL_PROVIDER=brevo.")

    if settings.AUTH_ALLOW_LOCAL_HS256 and len(settings.AUTH_JWT_SECRET) < 32:
        errors.append("AUTH_JWT_SECRET must be at least 32 characters when HS256 is enabled.")

    if errors:
        raise RuntimeError("Invalid DialNest startup configuration: " + " ".join(errors))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance validated at startup."""
    settings = Settings()
    validate_startup_configuration(settings)
    return settings
