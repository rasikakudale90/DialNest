"""Tests for strict environment-driven configuration and fail-fast validation."""

from __future__ import annotations

import pytest
from dialnest_api.core.config import Settings, validate_startup_configuration
from dialnest_api.core.logging import redact_mapping


def test_local_settings_validate_cleanly() -> None:
    cfg = Settings(
        APP_ENV="local",
        AUTH_ALLOW_LOCAL_HS256=True,
        AUTH_JWT_SECRET="local-only-secret-at-least-32-characters-long",
    )
    validate_startup_configuration(cfg)


def test_production_rejects_local_shortcuts_and_missing_secrets() -> None:
    cfg = Settings(
        _env_file=None,
        APP_ENV="production",
        DATABASE_URL="postgresql+psycopg://dialnest:dialnest_local_only@localhost:5432/dialnest",
        AUTH_ALLOW_LOCAL_HS256=True,
        AUTH_JWT_SECRET="local-only-secret-at-least-32-characters-long",
        STORAGE_PROVIDER="local",
        AI_PROVIDER="mock",
    )
    with pytest.raises(RuntimeError) as exc_info:
        validate_startup_configuration(cfg)

    msg = str(exc_info.value)
    assert "DATABASE_URL" in msg
    assert "AUTH_ISSUER_URL" in msg
    assert "AUTH_ALLOW_LOCAL_HS256" in msg
    assert "STORAGE_PROVIDER" in msg
    assert "AI_PROVIDER" in msg
    # Secrets must never be echoed into startup errors
    assert "local-only-secret" not in msg


def test_production_validates_when_explicitly_configured() -> None:
    cfg = Settings(
        APP_ENV="production",
        DATABASE_URL="postgresql+psycopg://prod_user:strong_pw@db.example.com:5432/dialnest",
        AUTH_ISSUER_URL="https://auth.example.com/auth/v1",
        AUTH_JWKS_URL="https://auth.example.com/auth/v1/.well-known/jwks.json",
        AUTH_ALLOW_LOCAL_HS256=False,
        STORAGE_PROVIDER="supabase",
        STORAGE_BUCKET_PRIVATE="dialnest-prod-recordings",
        STORAGE_ACCESS_KEY_ID="prod-key-id",
        STORAGE_SECRET_ACCESS_KEY="prod-secret-key",
        REDIS_URL="redis://redis.example.com:6379/0",
        AI_PROVIDER="gemini",
        AI_API_KEY="gemini-key-placeholder",
        EMAIL_PROVIDER="brevo",
        EMAIL_API_KEY="brevo-key-placeholder",
    )
    validate_startup_configuration(cfg)


def test_log_redaction_masks_sensitive_fields() -> None:
    raw = {
        "method": "POST",
        "authorization": "Bearer super-secret-jwt",
        "nested": {"signed_url": "https://private.example/file?sig=abc", "duration_ms": 12},
        "transcript": "Customer private call content",
    }
    redacted = redact_mapping(raw)
    assert redacted["method"] == "POST"
    assert redacted["authorization"] == "[REDACTED]"
    assert redacted["nested"]["signed_url"] == "[REDACTED]"
    assert redacted["nested"]["duration_ms"] == 12
    assert redacted["transcript"] == "[REDACTED]"
