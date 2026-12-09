"""Phase 8 completeness tests: auth/me, CRM CRUD/export, calls, retry, outbox, and sweeps."""

from __future__ import annotations

import hashlib
import hmac
import struct
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from conftest import TEST_JWT_SECRET, issue_test_jwt
from dialnest_api.application.ai_service import (
    dispatch_queued_outbox_jobs,
    process_recording_job,
)
from dialnest_api.core.config import Settings
from dialnest_api.infrastructure.ai_provider import (
    AiAnalysisOutput,
    MockAiProviderAdapter,
    PermanentAiProviderError,
)
from dialnest_api.infrastructure.db import Base
from dialnest_api.infrastructure.models_ops import Notification
from dialnest_api.infrastructure.models_recordings import Recording
from dialnest_api.infrastructure.storage import LocalStorageAdapter
from dialnest_api.main import create_app
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


def _hdr(token: str, org_id: str | None = None, **extra: str) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {token}", **extra}
    if org_id is not None:
        headers["X-Organization-Id"] = org_id
    return headers


def _valid_wav_bytes(byte_count: int = 128) -> bytes:
    payload = b"\x00\x01" * max(8, byte_count // 2)
    header = (
        b"RIFF"
        + struct.pack("<I", 36 + len(payload))
        + b"WAVEfmt "
        + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 16000, 2, 16)
        + b"data"
        + struct.pack("<I", len(payload))
    )
    return header + payload


def test_auth_me_invitations_full_crm_crud_convert_import_export_and_timeline(
    client: TestClient,
) -> None:
    owner = issue_test_jwt(sub="sub-p8-owner", email="p8owner@example.com", full_name="Owner P8")
    rep = issue_test_jwt(sub="sub-p8-rep", email="p8rep@example.com", full_name="Rep P8")

    # 1. /auth/me before org context
    me0 = client.get("/api/v1/auth/me", headers=_hdr(owner))
    assert me0.status_code == 200
    assert me0.json()["user"]["email"] == "p8owner@example.com"
    assert me0.json()["active_context"] is None

    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "P8 Acme Corp", "slug": "p8-acme-corp"},
        headers=_hdr(owner),
    ).json()["id"]

    # /auth/me WITH active org context resolves permissions & scope
    me1 = client.get("/api/v1/auth/me", headers=_hdr(owner, org_id))
    assert me1.status_code == 200
    assert me1.json()["active_context"]["effective_scope"] == "organization"
    assert "crm:export" in me1.json()["active_context"]["effective_permissions"]

    # Invite rep & verify GET /invitations
    roles = client.get("/api/v1/roles", headers=_hdr(owner, org_id)).json()
    rep_role_id = next(r["id"] for r in roles if r["slug"] == "employee")
    inv = client.post(
        "/api/v1/invitations",
        json={"email": "p8rep@example.com", "role_id": rep_role_id},
        headers=_hdr(owner, org_id),
    ).json()
    inv_list = client.get("/api/v1/invitations?status=pending", headers=_hdr(owner, org_id))
    assert inv_list.status_code == 200
    assert inv_list.json()["total"] == 1
    assert inv_list.json()["items"][0]["email"] == "p8rep@example.com"

    rep_membership_id = client.post(
        "/api/v1/invitations/accept",
        json={"token": inv["invite_token"]},
        headers=_hdr(rep),
    ).json()["id"]

    # Custom pipeline + stages
    pipe = client.post(
        "/api/v1/crm/pipelines",
        json={"name": "Enterprise India", "entity_type": "deal", "is_default": False},
        headers=_hdr(owner, org_id),
    )
    assert pipe.status_code == 201
    stage1 = client.post(
        f"/api/v1/crm/pipelines/{pipe.json()['id']}/stages",
        json={"name": "Discovery", "position": 1},
        headers=_hdr(owner, org_id),
    )
    assert stage1.status_code == 201

    # Account GET / PATCH + version conflict
    acc = client.post(
        "/api/v1/crm/accounts",
        json={"name": "Bharat Logistics", "industry": "Supply Chain"},
        headers=_hdr(owner, org_id),
    ).json()
    acc_get = client.get(f"/api/v1/crm/accounts/{acc['id']}", headers=_hdr(owner, org_id))
    assert acc_get.status_code == 200
    acc_patch = client.patch(
        f"/api/v1/crm/accounts/{acc['id']}",
        json={"expected_version": 1, "website": "https://bharat.example.com"},
        headers=_hdr(owner, org_id),
    )
    assert acc_patch.status_code == 200
    assert acc_patch.json()["version"] == 2
    assert (
        client.patch(
            f"/api/v1/crm/accounts/{acc['id']}",
            json={"expected_version": 1, "name": "Stale"},
            headers=_hdr(owner, org_id),
        ).status_code
        == 409
    )

    # Bulk contact CSV preview & commit
    csv_payload = (
        "full_name,email,phone\n"
        "Asha Rao,asha@example.com,+91 98111 22333\n"
        ",bad-email,notaphone\n"
        "=FormulaUser,formula@example.com,9811122444\n"
    )
    prev = client.post(
        "/api/v1/crm/contacts/import-preview",
        json={"csv_text": csv_payload},
        headers=_hdr(owner, org_id),
    )
    assert prev.status_code == 200
    assert prev.json()["valid_count"] == 2
    assert prev.json()["error_count"] == 1
    committed = client.post(
        "/api/v1/crm/contacts/import-commit",
        json={"csv_text": csv_payload},
        headers=_hdr(owner, org_id),
    )
    assert committed.status_code == 201
    assert committed.json()["created_count"] == 2
    first_contact_id = committed.json()["created_contact_ids"][0]
    assert (
        client.get(
            f"/api/v1/crm/contacts/{first_contact_id}", headers=_hdr(owner, org_id)
        ).status_code
        == 200
    )

    # Lead GET / PATCH / Convert -> Opportunity GET / PATCH
    lead = client.post(
        "/api/v1/crm/leads",
        json={
            "title": "Cloud Call Suite",
            "full_name": "Kiran Mehta",
            "phone": "9820012345",
            "account_id": acc["id"],
        },
        headers=_hdr(owner, org_id),
    ).json()
    assert (
        client.get(f"/api/v1/crm/leads/{lead['id']}", headers=_hdr(owner, org_id)).status_code
        == 200
    )
    lead_upd = client.patch(
        f"/api/v1/crm/leads/{lead['id']}",
        json={"expected_version": 1, "disposition": "Hot"},
        headers=_hdr(owner, org_id),
    )
    assert lead_upd.status_code == 200
    assert lead_upd.json()["disposition"] == "Hot"

    conv = client.post(
        f"/api/v1/crm/leads/{lead['id']}/convert",
        json={"create_deal": True, "amount_minor": 250000},
        headers=_hdr(owner, org_id),
    )
    assert conv.status_code == 200
    assert conv.json()["lead"]["is_archived"] is True
    conv_contact_id = conv.json()["contact"]["id"]
    deal_id = conv.json()["opportunity"]["id"]

    deal_patch = client.patch(
        f"/api/v1/crm/opportunities/{deal_id}",
        json={"expected_version": 1, "amount_minor": 300000},
        headers=_hdr(owner, org_id),
    )
    assert deal_patch.status_code == 200
    assert deal_patch.json()["amount_minor"] == 300000

    # Assign task to rep -> auto-notification emitted + PATCH task completion
    task = client.post(
        "/api/v1/crm/tasks",
        json={
            "title": "Follow up quote",
            "assigned_to_membership_id": rep_membership_id,
            "entity_type": "contact",
            "entity_id": conv_contact_id,
        },
        headers=_hdr(owner, org_id),
    )
    assert task.status_code == 201
    rep_notifs = client.get("/api/v1/notifications", headers=_hdr(rep, org_id)).json()["items"]
    assert any(n["event_type"] == "task.assigned" for n in rep_notifs)

    task_done = client.patch(
        f"/api/v1/crm/tasks/{task.json()['id']}",
        json={"expected_version": 1, "status": "completed"},
        headers=_hdr(rep, org_id),
    )
    assert task_done.status_code == 200
    assert task_done.json()["status"] == "completed"

    # Log call linked to converted contact -> GET /calls, GET /calls/{id}?include_timeline=true
    call = client.post(
        "/api/v1/calls",
        json={
            "direction": "outgoing",
            "phone_number": "9820012345",
            "duration_seconds": 42,
            "contact_id": conv_contact_id,
        },
        headers=_hdr(owner, org_id),
    ).json()
    calls_page = client.get(
        f"/api/v1/calls?contact_id={conv_contact_id}", headers=_hdr(owner, org_id)
    )
    assert calls_page.status_code == 200
    assert calls_page.json()["total"] == 1
    call_detail = client.get(
        f"/api/v1/calls/{call['id']}?include_timeline=true", headers=_hdr(owner, org_id)
    )
    assert call_detail.status_code == 200
    kinds = {item["kind"] for item in call_detail.json()["contact_timeline"]}
    assert {"call", "task"} <= kinds

    # Export CRM CSV neutralizes formula injection (=FormulaUser -> '=FormulaUser)
    exp = client.get("/api/v1/crm/export?entity_type=contacts", headers=_hdr(owner, org_id))
    assert exp.status_code == 200
    assert "'=FormulaUser" in exp.text
    assert (
        client.get("/api/v1/crm/export?entity_type=contacts", headers=_hdr(rep, org_id)).status_code
        == 403
    )


def test_recording_manual_retry_preserves_corrections_and_outbox_dispatch(
    client: TestClient, api_app: FastAPI, tmp_path: Path
) -> None:
    storage = LocalStorageAdapter(
        str(tmp_path), "http://testserver", "test-secret-32-chars-minimum"
    )
    api_app.state.storage_adapter = storage  # type: ignore[attr-defined]

    owner = issue_test_jwt(sub="sub-retry-owner", email="retryowner@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Retry Corp", "slug": "retry-corp"},
        headers=_hdr(owner),
    ).json()["id"]

    wav = _valid_wav_bytes(120)
    init = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "call.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner, org_id, **{"Idempotency-Key": "retry-upload-1"}),
    ).json()
    rec_id = init["recording_id"]
    client.put(init["upload_url"].replace("http://testserver", ""), content=wav)
    fin = client.post(f"/api/v1/recordings/{rec_id}/finalize", json={}, headers=_hdr(owner, org_id))
    job_id = uuid.UUID(fin.json()["job_id"])

    dispatched_ids: list[uuid.UUID] = []
    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        assert dispatch_queued_outbox_jobs(s, broker_sender=dispatched_ids.append) == 1
        assert dispatched_ids == [job_id]
        # Second outbox poll does not duplicate dispatch for already-dispatched job
        assert dispatch_queued_outbox_jobs(s, broker_sender=dispatched_ids.append) == 0

        # Run AI initially so human segment correction exists
        process_recording_job(
            s, job_id=job_id, storage=storage, ai_provider=MockAiProviderAdapter()
        )
        s.commit()

    intel = client.get(
        f"/api/v1/ai/recordings/{rec_id}/intelligence", headers=_hdr(owner, org_id)
    ).json()
    seg_id = intel["transcript"]["segments"][0]["id"]
    corr = client.patch(
        f"/api/v1/ai/segments/{seg_id}/correction",
        json={"corrected_text": "Human-verified greeting line"},
        headers=_hdr(owner, org_id),
    )
    assert corr.status_code == 200

    # Simulate permanent/manual retry failure then authorize manual retry endpoint
    class _PermFail(MockAiProviderAdapter):
        def analyze_audio(self, **kwargs: Any) -> AiAnalysisOutput:
            raise PermanentAiProviderError("Simulated permanent provider error.")

    retry_res = client.post(f"/api/v1/recordings/{rec_id}/retry", headers=_hdr(owner, org_id))
    assert retry_res.status_code == 200
    assert retry_res.json()["processing_state"] == "queued"
    job2_id = uuid.UUID(retry_res.json()["job_id"])

    with factory() as s:
        job2 = process_recording_job(s, job_id=job2_id, storage=storage, ai_provider=_PermFail())
        s.commit()
        assert job2.status == "dead_letter"
        notifs = list(
            s.scalars(
                select(Notification).where(Notification.organization_id == uuid.UUID(org_id))
            ).all()
        )
        assert any(n.event_type == "ai.processing_failed" for n in notifs)

    # Manual retry succeeds from failed_terminal & preserves human correction
    retry2 = client.post(f"/api/v1/recordings/{rec_id}/retry", headers=_hdr(owner, org_id))
    assert retry2.status_code == 200
    job3_id = uuid.UUID(retry2.json()["job_id"])
    with factory() as s:
        process_recording_job(
            s,
            job_id=job3_id,
            storage=storage,
            ai_provider=MockAiProviderAdapter(),
        )
        s.commit()

    intel_after = client.get(
        f"/api/v1/ai/recordings/{rec_id}/intelligence", headers=_hdr(owner, org_id)
    ).json()
    assert intel_after["transcript"]["segments"][0]["corrected_text"] == (
        "Human-verified greeting line"
    )


def test_signed_webhook_replay_disable_and_retention_sweep(
    client: TestClient, api_app: FastAPI, tmp_path: Path
) -> None:
    storage = LocalStorageAdapter(
        str(tmp_path), "http://testserver", "test-secret-32-chars-minimum"
    )
    api_app.state.storage_adapter = storage  # type: ignore[attr-defined]
    webhook_secret = "super-secret-telephony-signing-key-32c"
    api_app.state.settings.TELEPHONY_WEBHOOK_SECRET = webhook_secret

    owner = issue_test_jwt(sub="sub-wh-owner", email="whowner@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Webhook Sweep Org", "slug": "wh-sweep-org"},
        headers=_hdr(owner),
    ).json()["id"]

    # Enable telephony integration connection
    put_conn = client.put(
        "/api/v1/integrations/telephony/exotel",
        json={"display_name": "Exotel India", "is_enabled": True, "webhook_key_id": "k1"},
        headers=_hdr(owner, org_id),
    )
    assert put_conn.status_code == 200
    assert (
        len(client.get("/api/v1/integrations/telephony", headers=_hdr(owner, org_id)).json()) == 1
    )

    # Valid signed webhook WITHOUT bearer JWT succeeds
    payload_bytes = (
        b'{"external_event_id":"sig-evt-1","event_type":"call.ended","payload":{"sid":"1"}}'
    )
    now_ts = str(int(time.time()))
    sig = hmac.new(
        webhook_secret.encode("utf-8"), f"{now_ts}.".encode() + payload_bytes, hashlib.sha256
    ).hexdigest()
    ok_wh = client.post(
        "/api/v1/integrations/telephony/exotel/webhook",
        content=payload_bytes,
        headers={
            "Content-Type": "application/json",
            "X-Organization-Id": org_id,
            "X-DialNest-Timestamp": now_ts,
            "X-DialNest-Signature": f"sha256={sig}",
        },
    )
    assert ok_wh.status_code == 200
    assert ok_wh.json()["duplicate"] is False

    # Stale timestamp (>300s) rejected as replay
    old_ts = str(int(time.time()) - 900)
    old_sig = hmac.new(
        webhook_secret.encode("utf-8"), f"{old_ts}.".encode() + payload_bytes, hashlib.sha256
    ).hexdigest()
    replay_wh = client.post(
        "/api/v1/integrations/telephony/exotel/webhook",
        content=payload_bytes,
        headers={
            "Content-Type": "application/json",
            "X-Organization-Id": org_id,
            "X-DialNest-Timestamp": old_ts,
            "X-DialNest-Signature": old_sig,
        },
    )
    assert replay_wh.status_code == 401
    assert replay_wh.json()["error"]["code"] == "WEBHOOK_REPLAY_EXPIRED"

    # Disabling integration rejects webhook cleanly without breaking CRM
    client.put(
        "/api/v1/integrations/telephony/exotel",
        json={"display_name": "Exotel India", "is_enabled": False},
        headers=_hdr(owner, org_id),
    )
    disabled_wh = client.post(
        "/api/v1/integrations/telephony/exotel/webhook",
        content=payload_bytes,
        headers={
            "Content-Type": "application/json",
            "X-Organization-Id": org_id,
            "X-DialNest-Timestamp": now_ts,
            "X-DialNest-Signature": sig,
        },
    )
    assert disabled_wh.status_code == 409
    assert disabled_wh.json()["error"]["code"] == "INTEGRATION_DISABLED"

    # Retention sweep deletes expired active recording while skipping legal_hold recording
    wav = _valid_wav_bytes(96)
    rec_exp = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "old.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner, org_id, **{"Idempotency-Key": "sweep-old"}),
    ).json()["recording_id"]
    rec_hold = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "hold.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner, org_id, **{"Idempotency-Key": "sweep-hold"}),
    ).json()["recording_id"]
    client.post(
        f"/api/v1/governance/recordings/{rec_hold}/legal-hold",
        json={"hold": True},
        headers=_hdr(owner, org_id),
    )
    client.put(
        "/api/v1/governance/retention-policy",
        json={
            "recording_retention_days": 1,
            "transcript_retention_days": 1,
            "audit_retention_days": 365,
            "legal_hold_enabled": False,
        },
        headers=_hdr(owner, org_id),
    )

    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        for rid in (rec_exp, rec_hold):
            row = s.scalar(select(Recording).where(Recording.id == uuid.UUID(rid)))
            assert row is not None
            row.created_at = datetime.now(UTC) - timedelta(days=10)
        s.commit()

    sweep = client.post("/api/v1/governance/retention-sweep", headers=_hdr(owner, org_id))
    assert sweep.status_code == 200
    assert sweep.json()["deleted_recordings"] == 1
    assert sweep.json()["skipped_legal_hold"] == 1


def test_rate_limiter_enforces_429_with_retry_after_and_error_envelope() -> None:
    settings = Settings(
        APP_ENV="test",
        DATABASE_URL="sqlite+pysqlite:///:memory:",
        AUTH_ISSUER_URL="https://auth.test.dialnest.local/auth/v1",
        AUTH_JWT_AUDIENCE="authenticated",
        AUTH_JWT_SECRET=TEST_JWT_SECRET,
        AUTH_ALLOW_LOCAL_HS256=True,
        RATE_LIMIT_ENABLED=True,
        RATE_LIMIT_SENSITIVE_PER_MINUTE=2,
    )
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

    with TestClient(app) as c:
        owner = issue_test_jwt(sub="sub-rl-owner", email="rlowner@example.com")
        org_id = c.post(
            "/api/v1/organizations",
            json={"name": "RL Org", "slug": "rl-org"},
            headers=_hdr(owner),
        ).json()["id"]

        r1 = c.get("/api/v1/crm/export", headers=_hdr(owner, org_id))
        r2 = c.get("/api/v1/crm/export", headers=_hdr(owner, org_id))
        r3 = c.get("/api/v1/crm/export", headers=_hdr(owner, org_id))
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r3.status_code == 429
        assert r3.json()["error"]["code"] == "RATE_LIMITED"
        assert "request_id" in r3.json()["error"]
        assert int(r3.headers["Retry-After"]) >= 1

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
