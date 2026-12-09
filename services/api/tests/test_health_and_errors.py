"""Tests for health endpoints, correlation headers, and standardized error envelopes."""

from __future__ import annotations

from dialnest_api.core.config import Settings
from dialnest_api.core.errors import ConflictError
from dialnest_api.main import create_app
from fastapi import APIRouter
from fastapi.testclient import TestClient


def _make_test_app() -> tuple[TestClient, object]:
    app = create_app(Settings(APP_ENV="test"))

    probe_router = APIRouter()

    @probe_router.get("/_test/conflict")
    def raise_conflict() -> None:
        raise ConflictError("Duplicate resource detected.")

    @probe_router.get("/_test/crash")
    def raise_crash() -> None:
        raise RuntimeError("SELECT * FROM secret_internal_table")

    @probe_router.get("/_test/validate/{item_id}")
    def validate_item(item_id: int) -> dict[str, int]:
        return {"item_id": item_id}

    app.include_router(probe_router, prefix="/api/v1")
    return TestClient(app, raise_server_exceptions=False), app


def test_health_live_returns_ok_and_request_id() -> None:
    client, _ = _make_test_app()
    resp = client.get("/api/v1/health/live", headers={"X-Request-ID": "req-phase1-123"})
    assert resp.status_code == 200
    assert resp.headers["X-Request-ID"] == "req-phase1-123"
    assert resp.json() == {"status": "ok", "service": "dialnest-api", "environment": "test"}


def test_health_ready_reports_ready_and_degraded_states() -> None:
    client, app = _make_test_app()
    app.state.db_health_probe = lambda: True  # type: ignore[attr-defined]
    app.state.redis_health_probe = lambda: True  # type: ignore[attr-defined]
    ok_resp = client.get("/api/v1/health/ready")
    assert ok_resp.status_code == 200
    assert ok_resp.json() == {
        "status": "ready",
        "dependencies": {"database": "ok", "redis": "ok"},
    }

    app.state.redis_health_probe = lambda: False  # type: ignore[attr-defined]
    degraded_resp = client.get("/api/v1/health/ready")
    assert degraded_resp.status_code == 503
    assert degraded_resp.json() == {
        "status": "degraded",
        "dependencies": {"database": "ok", "redis": "unavailable"},
    }


def test_standardized_error_envelopes_hide_internals() -> None:
    client, _ = _make_test_app()

    conflict = client.get("/api/v1/api/_test/conflict")
    assert conflict.status_code == 404  # double /api prefix check
    conflict2 = client.get("/api/v1/_test/conflict")
    assert conflict2.status_code == 409
    body2 = conflict2.json()
    assert body2["error"]["code"] == "CONFLICT"
    assert body2["error"]["request_id"]

    validation = client.get("/api/v1/_test/validate/not-an-int")
    assert validation.status_code == 422
    v_body = validation.json()
    assert v_body["error"]["code"] == "VALIDATION_ERROR"
    assert len(v_body["error"]["field_errors"]) == 1

    crash = client.get("/api/v1/_test/crash")
    assert crash.status_code == 500
    c_body = crash.json()
    assert c_body["error"]["code"] == "INTERNAL_ERROR"
    assert "secret_internal_table" not in crash.text
    assert "RuntimeError" not in crash.text
