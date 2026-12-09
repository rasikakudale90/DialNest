"""Phase 7 security hardening, retention, legal hold, and cascading deletion tests."""

from __future__ import annotations

import uuid
from pathlib import Path

from conftest import issue_test_jwt
from dialnest_api.application.ai_service import process_recording_job
from dialnest_api.infrastructure.ai_provider import MockAiProviderAdapter
from dialnest_api.infrastructure.models_recordings import (
    AiInsight,
    Recording,
    Transcript,
    TranscriptSegment,
)
from dialnest_api.infrastructure.storage import LocalStorageAdapter
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker


def _hdr(token: str, org_id: str | None = None, **extra: str) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {token}", **extra}
    if org_id:
        headers["X-Organization-Id"] = org_id
    return headers


def test_security_headers_and_injection_resistance(client: TestClient) -> None:
    live = client.get("/api/v1/health/live")
    assert live.status_code == 200
    assert live.headers["X-Content-Type-Options"] == "nosniff"
    assert live.headers["X-Frame-Options"] == "DENY"
    assert live.headers["Referrer-Policy"] == "no-referrer"

    owner = issue_test_jwt(sub="sub-sec-owner", email="secowner@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Sec Org", "slug": "sec-org"},
        headers=_hdr(owner),
    ).json()["id"]

    # SQL injection payload in search query must be parameterized safely and return 200 empty
    sqli = client.get(
        "/api/v1/crm/contacts?q=' OR 1=1 --",
        headers=_hdr(owner, org_id),
    )
    assert sqli.status_code == 200
    assert sqli.json()["total"] == 0


def test_retention_legal_hold_and_cascading_recording_deletion(
    client: TestClient, api_app: FastAPI, tmp_path: Path
) -> None:
    storage = LocalStorageAdapter(
        str(tmp_path), "http://testserver", "test-secret-32-chars-minimum"
    )
    api_app.state.storage_adapter = storage  # type: ignore[attr-defined]

    owner_a = issue_test_jwt(sub="sub-gov-a", email="gova@example.com")
    owner_b = issue_test_jwt(sub="sub-gov-b", email="govb@example.com")
    org_a = client.post(
        "/api/v1/organizations",
        json={"name": "Gov Org A", "slug": "gov-org-a"},
        headers=_hdr(owner_a),
    ).json()["id"]
    org_b = client.post(
        "/api/v1/organizations",
        json={"name": "Gov Org B", "slug": "gov-org-b"},
        headers=_hdr(owner_b),
    ).json()["id"]

    wav = b"RIFF\x24\x00\x00\x00WAVEfmt " + (b"\x00" * 140)
    init = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "gov.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner_a, org_a, **{"Idempotency-Key": "gov-up-1"}),
    ).json()
    rec_id = init["recording_id"]
    storage_key = init["storage_key"]
    client.put(init["upload_url"].replace("http://testserver", ""), content=wav)
    fin = client.post(
        f"/api/v1/recordings/{rec_id}/finalize",
        json={"duration_seconds": 25},
        headers=_hdr(owner_a, org_a),
    ).json()

    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        process_recording_job(
            s,
            job_id=uuid.UUID(fin["job_id"]),
            storage=storage,
            ai_provider=MockAiProviderAdapter(),
        )
        s.commit()

    # Cross-tenant deletion request MUST be denied (404)
    assert (
        client.post(
            f"/api/v1/governance/recordings/{rec_id}/delete",
            headers=_hdr(owner_b, org_b),
        ).status_code
        == 404
    )

    # Legal hold blocks deletion with explicit status and reason (US-023 AC2)
    assert (
        client.post(
            f"/api/v1/governance/recordings/{rec_id}/legal-hold",
            json={"hold": True},
            headers=_hdr(owner_a, org_a),
        ).status_code
        == 200
    )
    blocked = client.post(
        f"/api/v1/governance/recordings/{rec_id}/delete",
        headers=_hdr(owner_a, org_a),
    )
    assert blocked.status_code == 200
    assert blocked.json()["status"] == "blocked_legal_hold"
    assert "legal hold" in blocked.json()["block_reason"].lower()

    # Release legal hold -> cascading deletion wipes storage & derived AI artifacts (US-023 AC1)
    client.post(
        f"/api/v1/governance/recordings/{rec_id}/legal-hold",
        json={"hold": False},
        headers=_hdr(owner_a, org_a),
    )
    deleted = client.post(
        f"/api/v1/governance/recordings/{rec_id}/delete",
        headers=_hdr(owner_a, org_a),
    )
    assert deleted.status_code == 200
    d_body = deleted.json()
    assert d_body["status"] == "completed"
    assert d_body["deleted_artifacts_summary"]["storage_object_deleted"] is True
    assert d_body["deleted_artifacts_summary"]["transcripts_deleted"] == 1
    assert d_body["deleted_artifacts_summary"]["transcript_segments_deleted"] == 2
    assert d_body["deleted_artifacts_summary"]["ai_insights_deleted"] == 2

    # Playback URL and intelligence endpoints now deny/return 404
    assert (
        client.get(
            f"/api/v1/recordings/{rec_id}/playback-url", headers=_hdr(owner_a, org_a)
        ).status_code
        == 404
    )
    assert (
        client.get(
            f"/api/v1/ai/recordings/{rec_id}/intelligence", headers=_hdr(owner_a, org_a)
        ).status_code
        == 404
    )

    # Confirm DB rows & storage file are physically gone
    assert not (tmp_path / storage_key).exists()
    with factory() as s:
        rec_row = s.scalar(select(Recording).where(Recording.id == uuid.UUID(rec_id)))
        assert rec_row is not None
        assert rec_row.retention_state == "deleted"
        assert (
            s.scalar(select(Transcript).where(Transcript.recording_id == uuid.UUID(rec_id))) is None
        )
        assert (
            s.scalar(
                select(TranscriptSegment).where(
                    TranscriptSegment.organization_id == uuid.UUID(org_a)
                )
            )
            is None
        )
        assert (
            s.scalar(select(AiInsight).where(AiInsight.recording_id == uuid.UUID(rec_id))) is None
        )

    # Deletion requests & audit trail preserve completion evidence
    reqs = client.get("/api/v1/governance/deletion-requests", headers=_hdr(owner_a, org_a)).json()
    assert len(reqs) == 2
    assert reqs[0]["status"] == "completed"
    audits = client.get("/api/v1/audit-events", headers=_hdr(owner_a, org_a)).json()["items"]
    assert any(a["action"] == "governance.recording_deleted" for a in audits)
