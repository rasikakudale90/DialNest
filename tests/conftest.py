"""Shared pytest fixtures for DialNest API integration & tenant-isolation tests."""

from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from dialnest_api.core.config import Settings
from dialnest_api.infrastructure import models as _models  # noqa: F401
from dialnest_api.infrastructure import models_crm as _models_crm  # noqa: F401
from dialnest_api.infrastructure import models_governance as _models_gov  # noqa: F401
from dialnest_api.infrastructure import models_ops as _models_ops  # noqa: F401
from dialnest_api.infrastructure import models_recordings as _models_rec  # noqa: F401
from dialnest_api.infrastructure.db import Base
from dialnest_api.main import create_app
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

TEST_JWT_SECRET = "dialnest-test-only-hs256-secret-minimum-32-chars"
TEST_ISSUER = "https://auth.test.dialnest.local/auth/v1"
TEST_AUDIENCE = "authenticated"


def make_test_settings() -> Settings:
    return Settings(
        APP_ENV="test",
        DATABASE_URL="sqlite+pysqlite:///:memory:",
        AUTH_ISSUER_URL=TEST_ISSUER,
        AUTH_JWT_AUDIENCE=TEST_AUDIENCE,
        AUTH_JWT_SECRET=TEST_JWT_SECRET,
        AUTH_ALLOW_LOCAL_HS256=True,
    )


def issue_test_jwt(
    *,
    sub: str,
    email: str,
    full_name: str = "Test User",
    issued_at: datetime | None = None,
    expires_delta: timedelta = timedelta(hours=1),
    secret: str = TEST_JWT_SECRET,
) -> str:
    now = datetime.now(UTC)
    iat = issued_at or now
    payload = {
        "sub": sub,
        "email": email,
        "aud": TEST_AUDIENCE,
        "iss": TEST_ISSUER,
        "iat": int(iat.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
        "user_metadata": {"full_name": full_name},
    }
    return jwt.encode(payload, secret, algorithm="HS256")


@pytest.fixture()
def api_app() -> Generator[FastAPI]:
    settings = make_test_settings()
    app = create_app(settings)
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    app.state.db_engine = engine
    app.state.db_session_factory = sessionmaker(
        bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
    )
    yield app
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def client(api_app: FastAPI) -> Generator[TestClient]:
    with TestClient(api_app, raise_server_exceptions=False) as test_client:
        yield test_client
