"""Integration, worker recovery, AI provenance, and media isolation tests (Phase 5)."""

from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

from conftest import issue_test_jwt
from dialnest_api.application.ai_service import (
    process_recording_job,
    reap_stale_processing_jobs,
)
from dialnest_api.infrastructure.ai_provider import (
    AiAnalysisOutput,
    MockAiProviderAdapter,
    RetryableAiProviderError,
)
from dialnest_api.infrastructure.models_crm import Task
from dialnest_api.infrastructure.models_recordings import (
    AiInsight,
    ProcessingJob,
    ReviewDecision,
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


def _valid_wav_bytes(payload_size: int = 128) -> bytes:
    return b"RIFF\x24\x00\x00\x00WAVEfmt " + (b"\x00" * payload_size)


class _FlakyAiProvider:
    def analyze_audio(
        self, *, audio_bytes: bytes, mime_type: str, prompt_version: str
    ) -> AiAnalysisOutput:
        raise RetryableAiProviderError("429 quota temporarily exceeded")


def test_recording_upload_dedup_revocation_and_cross_tenant_isolation(
    client: TestClient, api_app: FastAPI, tmp_path: Path
) -> None:
    storage = LocalStorageAdapter(
        str(tmp_path), "http://testserver", "test-secret-32-chars-minimum"
    )
    api_app.state.storage_adapter = storage  # type: ignore[attr-defined]

    owner_a = issue_test_jwt(sub="sub-rec-a", email="reca@example.com")
    owner_b = issue_test_jwt(sub="sub-rec-b", email="recb@example.com")
    org_a = client.post(
        "/api/v1/organizations",
        json={"name": "Rec Org A", "slug": "rec-org-a"},
        headers=_hdr(owner_a),
    ).json()["id"]
    org_b = client.post(
        "/api/v1/organizations",
        json={"name": "Rec Org B", "slug": "rec-org-b"},
        headers=_hdr(owner_b),
    ).json()["id"]

    # Device sync blocked until explicitly authorized (FR-GOV-004)
    blocked_sync = client.post(
        "/api/v1/recordings/upload-sessions",
        json={
            "filename": "sim_call.wav",
            "mime_type": "audio/wav",
            "declared_bytes": 140,
            "source": "device_sync",
        },
        headers=_hdr(owner_a, org_a, **{"Idempotency-Key": "sync-1"}),
    )
    assert blocked_sync.status_code == 403

    # Grant device authorization -> sync allowed; revoke -> blocked again
    assert (
        client.put(
            "/api/v1/recordings/device-authorization",
            json={"status": "authorized", "supported_exposure": True, "device_brand": "Samsung"},
            headers=_hdr(owner_a, org_a),
        ).status_code
        == 200
    )
    assert (
        client.put(
            "/api/v1/recordings/device-authorization",
            json={"status": "revoked", "supported_exposure": True},
            headers=_hdr(owner_a, org_a),
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/recordings/upload-sessions",
            json={
                "filename": "sim_call.wav",
                "mime_type": "audio/wav",
                "declared_bytes": 140,
                "source": "device_sync",
            },
            headers=_hdr(owner_a, org_a, **{"Idempotency-Key": "sync-2"}),
        ).status_code
        == 403
    )

    # Spoofed magic bytes rejected on finalize
    spoof_init = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "../../evil.mp3", "mime_type": "audio/mpeg", "declared_bytes": 32},
        headers=_hdr(owner_a, org_a, **{"Idempotency-Key": "spoof-1"}),
    ).json()
    client.put(spoof_init["upload_url"].replace("http://testserver", ""), content=b"NOT_AUDIO_EXE")
    spoof_fin = client.post(
        f"/api/v1/recordings/{spoof_init['recording_id']}/finalize",
        json={},
        headers=_hdr(owner_a, org_a),
    )
    assert spoof_fin.status_code == 409

    # Valid manual import + idempotent upload init & finalize
    wav = _valid_wav_bytes(128)
    sha = hashlib.sha256(wav).hexdigest()
    init1 = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "call_101.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner_a, org_a, **{"Idempotency-Key": "upload-101"}),
    )
    assert init1.status_code == 201
    init_dup_key = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "call_101.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner_a, org_a, **{"Idempotency-Key": "upload-101"}),
    )
    assert init_dup_key.json()["deduplicated"] is True
    assert init_dup_key.json()["recording_id"] == init1.json()["recording_id"]

    rec_id = init1.json()["recording_id"]
    put_resp = client.put(
        init1.json()["upload_url"].replace("http://testserver", ""),
        content=wav,
    )
    assert put_resp.status_code == 200

    fin1 = client.post(
        f"/api/v1/recordings/{rec_id}/finalize",
        json={"duration_seconds": 45, "sha256_hint": sha},
        headers=_hdr(owner_a, org_a),
    )
    assert fin1.status_code == 200
    assert fin1.json()["processing_state"] == "queued"
    job_id = fin1.json()["job_id"]

    # Repeat finalize is idempotent and keeps same job_id
    fin2 = client.post(
        f"/api/v1/recordings/{rec_id}/finalize",
        json={"duration_seconds": 45, "sha256_hint": sha},
        headers=_hdr(owner_a, org_a),
    )
    assert fin2.status_code == 200
    assert fin2.json()["deduplicated"] is True
    assert fin2.json()["job_id"] == job_id

    # Duplicate content fingerprint with another Idempotency-Key is rejected (FR-CALL-004)
    init_same_audio = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "copy.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner_a, org_a, **{"Idempotency-Key": "upload-copy"}),
    ).json()
    client.put(init_same_audio["upload_url"].replace("http://testserver", ""), content=wav)
    fin_dup = client.post(
        f"/api/v1/recordings/{init_same_audio['recording_id']}/finalize",
        json={},
        headers=_hdr(owner_a, org_a),
    )
    assert fin_dup.status_code == 409
    assert fin_dup.json()["error"]["code"] == "DUPLICATE_RECORDING"

    # Tenant B CANNOT access Tenant A recording or playback URL
    assert (
        client.get(
            f"/api/v1/recordings/{rec_id}/playback-url", headers=_hdr(owner_b, org_b)
        ).status_code
        == 404
    )

    # Tenant A CAN obtain signed playback URL and stream bytes
    pb = client.get(f"/api/v1/recordings/{rec_id}/playback-url", headers=_hdr(owner_a, org_a))
    assert pb.status_code == 200
    dl = client.get(pb.json()["playback_url"].replace("http://testserver", ""))
    assert dl.status_code == 200
    assert dl.content == wav


def test_ai_pipeline_evidence_human_correction_survival_and_approval_queue(
    client: TestClient, api_app: FastAPI, tmp_path: Path
) -> None:
    storage = LocalStorageAdapter(
        str(tmp_path), "http://testserver", "test-secret-32-chars-minimum"
    )
    api_app.state.storage_adapter = storage  # type: ignore[attr-defined]

    owner = issue_test_jwt(sub="sub-ai-owner", email="aiowner@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "AI Org", "slug": "ai-org"},
        headers=_hdr(owner),
    ).json()["id"]

    # Log SIM call metadata with explicitly unavailable fields (FR-CALL-001)
    call_resp = client.post(
        "/api/v1/calls",
        json={
            "direction": "outgoing",
            "phone_number": "9812345678",
            "sim_slot": "SIM 1",
            "duration_seconds": 35,
            "unavailable_fields": ["carrier_name"],
        },
        headers=_hdr(owner, org_id),
    )
    assert call_resp.status_code == 201
    call_id = call_resp.json()["id"]

    wav = _valid_wav_bytes(160)
    init = client.post(
        "/api/v1/recordings/upload-sessions",
        json={
            "filename": "pune_call.wav",
            "mime_type": "audio/wav",
            "declared_bytes": len(wav),
            "call_id": call_id,
        },
        headers=_hdr(owner, org_id, **{"Idempotency-Key": "ai-upload-1"}),
    ).json()
    rec_id = init["recording_id"]
    client.put(init["upload_url"].replace("http://testserver", ""), content=wav)
    fin = client.post(
        f"/api/v1/recordings/{rec_id}/finalize",
        json={"duration_seconds": 35},
        headers=_hdr(owner, org_id),
    ).json()
    job_id = uuid.UUID(fin["job_id"])

    # Execute worker pipeline synchronously in test
    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        job = process_recording_job(
            s, job_id=job_id, storage=storage, ai_provider=MockAiProviderAdapter()
        )
        s.commit()
        assert job.status == "completed"

    intel = client.get(f"/api/v1/ai/recordings/{rec_id}/intelligence", headers=_hdr(owner, org_id))
    assert intel.status_code == 200
    body = intel.json()
    assert len(body["transcript"]["segments"]) == 2
    seg_ids = {s["id"] for s in body["transcript"]["segments"]}
    summary = next(i for i in body["insights"] if i["insight_type"] == "summary")
    budget = next(i for i in body["insights"] if i["insight_type"] == "budget")
    assert set(summary["evidence_segment_ids"]).issubset(seg_ids)
    assert budget["claim_kind"] == "unknown"
    assert budget["needs_review"] is True

    # Human corrects segment 0 and verifies summary insight
    seg0_id = body["transcript"]["segments"][0]["id"]
    corr_seg = client.patch(
        f"/api/v1/ai/segments/{seg0_id}/correction",
        json={"corrected_text": "Hello, following up on Pune East visit.", "reason": "Wrong zone"},
        headers=_hdr(owner, org_id),
    )
    assert corr_seg.status_code == 200

    corr_ins = client.patch(
        f"/api/v1/ai/insights/{summary['id']}/correction",
        json={"human_override_text": "Verified: Customer requested Pune East 3BHK brochure."},
        headers=_hdr(owner, org_id),
    )
    assert corr_ins.status_code == 200

    # Simulate an AI rerun -> human corrections MUST survive! (SRS §18.2 #8)
    with factory() as s:
        job_row = s.scalar(select(ProcessingJob).where(ProcessingJob.id == job_id))
        assert job_row is not None
        job_row.status = "queued"
        s.commit()
        process_recording_job(
            s, job_id=job_id, storage=storage, ai_provider=MockAiProviderAdapter()
        )
        s.commit()

        seg_after = s.scalar(
            select(TranscriptSegment).where(TranscriptSegment.id == uuid.UUID(seg0_id))
        )
        assert seg_after is not None
        assert seg_after.corrected_text == "Hello, following up on Pune East visit."
        ins_after = s.scalar(select(AiInsight).where(AiInsight.id == uuid.UUID(summary["id"])))
        assert ins_after is not None
        assert ins_after.is_human_verified is True
        assert (
            ins_after.human_override_text == "Verified: Customer requested Pune East 3BHK brochure."
        )
        assert len(list(s.scalars(select(ReviewDecision)).all())) == 2

    # Pending AI approval item -> approve creates CRM task with due_at=None (US-015 AC2)
    approvals = client.get("/api/v1/ai/approvals", headers=_hdr(owner, org_id)).json()
    assert len(approvals) == 1
    decision = client.post(
        f"/api/v1/ai/approvals/{approvals[0]['id']}/decision",
        json={"decision": "approve"},
        headers=_hdr(owner, org_id),
    )
    assert decision.status_code == 200
    assert decision.json()["status"] == "approved"

    with factory() as s:
        tasks = list(s.scalars(select(Task).where(Task.organization_id == uuid.UUID(org_id))).all())
        assert len(tasks) == 1
        assert tasks[0].source == "ai_approved"
        assert tasks[0].due_at is None


def test_worker_retry_dead_letter_lease_recovery_and_webhook_idempotency(
    client: TestClient, api_app: FastAPI, tmp_path: Path
) -> None:
    storage = LocalStorageAdapter(
        str(tmp_path), "http://testserver", "test-secret-32-chars-minimum"
    )
    api_app.state.storage_adapter = storage  # type: ignore[attr-defined]

    owner = issue_test_jwt(sub="sub-recov-owner", email="recov@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Recovery Org", "slug": "recovery-org"},
        headers=_hdr(owner),
    ).json()["id"]

    wav = _valid_wav_bytes(100)
    init = client.post(
        "/api/v1/recordings/upload-sessions",
        json={"filename": "flaky.wav", "mime_type": "audio/wav", "declared_bytes": len(wav)},
        headers=_hdr(owner, org_id, **{"Idempotency-Key": "flaky-1"}),
    ).json()
    client.put(init["upload_url"].replace("http://testserver", ""), content=wav)
    fin = client.post(
        f"/api/v1/recordings/{init['recording_id']}/finalize",
        json={},
        headers=_hdr(owner, org_id),
    ).json()
    job_id = uuid.UUID(fin["job_id"])

    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        # 3 bounded attempts transition to dead_letter & failed_terminal
        for _ in range(3):
            job = process_recording_job(
                s, job_id=job_id, storage=storage, ai_provider=_FlakyAiProvider()
            )
        s.commit()
        assert job.status == "dead_letter"
        assert job.attempt_count == 3

        # Simulate stale crashed worker job -> reaper recovers cleanly
        job.status = "running"
        job.attempt_count = 1
        job.lease_expires_at = datetime.now(UTC) - timedelta(minutes=10)
        s.commit()
        recovered = reap_stale_processing_jobs(s)
        s.commit()
        assert recovered == 1
        assert job.status == "failed_retryable"

    # Cloud telephony webhook idempotency (FR-CTI-002)
    wh1 = client.post(
        "/api/v1/integrations/telephony/exotel/webhook",
        json={"external_event_id": "evt-9001", "event_type": "call.completed", "payload": {}},
        headers=_hdr(owner, org_id),
    )
    assert wh1.status_code == 200
    assert wh1.json()["duplicate"] is False
    wh2 = client.post(
        "/api/v1/integrations/telephony/exotel/webhook",
        json={"external_event_id": "evt-9001", "event_type": "call.completed", "payload": {}},
        headers=_hdr(owner, org_id),
    )
    assert wh2.status_code == 200
    assert wh2.json()["duplicate"] is True
