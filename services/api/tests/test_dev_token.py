"""Tests for the local-development-only /api/v1/auth/dev-token endpoint."""

from __future__ import annotations

import uuid

from dialnest_api.application.auth_dependencies import get_db
from dialnest_api.core.config import Settings, get_settings
from dialnest_api.infrastructure.db import Base, create_db_engine
from dialnest_api.infrastructure.models import User
from dialnest_api.main import create_app
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker


def test_dev_token_issues_jwt_in_local_mode_and_404_otherwise(tmp_path) -> None:
    db_url = f"sqlite+pysqlite:///{tmp_path / 'dev_token.db'}"
    local_settings = Settings(
        _env_file=None,
        APP_ENV="local",
        DATABASE_URL=db_url,
        AUTH_ALLOW_LOCAL_HS256=True,
        AUTH_JWT_SECRET="local-only-secret-at-least-32-characters-long",
    )
    engine = create_db_engine(local_settings)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with SessionLocal() as db:
        db.add(
            User(
                id=uuid.uuid4(),
                auth_subject="local-dev-user-1",
                email="employee@dialnest.in",
                full_name="Test Employee",
                is_active=True,
            )
        )
        db.commit()

    def override_get_db():
        with SessionLocal() as db:
            yield db

    app = create_app(local_settings)
    app.dependency_overrides[get_settings] = lambda: local_settings
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    ok_resp = client.post("/api/v1/auth/dev-token", json={"email": "employee@dialnest.in"})
    assert ok_resp.status_code == 200
    token = ok_resp.json()["access_token"]

    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["user"]["email"] == "employee@dialnest.in"

    # Must return 404 when AUTH_ALLOW_LOCAL_HS256 is False
    prod_like = Settings(
        _env_file=None,
        APP_ENV="local",
        DATABASE_URL=db_url,
        AUTH_ALLOW_LOCAL_HS256=False,
        AUTH_ISSUER_URL="https://auth.example.com/auth/v1",
        AUTH_JWKS_URL="https://auth.example.com/auth/v1/.well-known/jwks.json",
    )
    app.dependency_overrides[get_settings] = lambda: prod_like
    blocked_resp = client.post("/api/v1/auth/dev-token", json={"email": "employee@dialnest.in"})
    assert blocked_resp.status_code == 404
