"""Integration and tenant-isolation tests for Phase 6 (Analytics, SSE, Notifications, Ops)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from conftest import issue_test_jwt
from dialnest_api.application.notifications_service import emit_notification
from dialnest_api.infrastructure.email_provider import ConsoleEmailProvider, EmailSendResult
from dialnest_api.infrastructure.models import OrganizationMembership
from dialnest_api.infrastructure.models_ops import NotificationDeliveryAttempt
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker


def _hdr(token: str, org_id: str | None = None, **extra: str) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {token}", **extra}
    if org_id:
        headers["X-Organization-Id"] = org_id
    return headers


class _FailingEmailProvider:
    def send_email(self, *, to_email: str, subject: str, text_body: str) -> EmailSendResult:
        return EmailSendResult(
            delivered=False,
            provider="brevo",
            error_message="Provider temporarily unavailable",
        )


def test_analytics_scope_unavailable_vs_zero_and_audited_export(client: TestClient) -> None:
    owner = issue_test_jwt(sub="sub-ana-owner", email="anaowner@example.com")
    rep = issue_test_jwt(sub="sub-ana-rep", email="anarep@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Analytics Org", "slug": "analytics-org"},
        headers=_hdr(owner),
    ).json()["id"]

    roles = client.get("/api/v1/roles", headers=_hdr(owner, org_id)).json()
    emp_role = next(r for r in roles if r["slug"] == "employee")
    inv = client.post(
        "/api/v1/invitations",
        json={"email": "anarep@example.com", "role_id": emp_role["id"]},
        headers=_hdr(owner, org_id),
    ).json()
    client.post(
        "/api/v1/invitations/accept",
        json={"token": inv["invite_token"]},
        headers=_hdr(rep),
    )

    # Owner logs a call with unavailable duration and a deal; rep has no analytics:export perm
    client.post(
        "/api/v1/calls",
        json={
            "direction": "missed",
            "phone_number": "=CMD|calc",
            "unavailable_fields": ["duration_seconds"],
        },
        headers=_hdr(owner, org_id),
    )
    client.post(
        "/api/v1/crm/tasks",
        json={
            "title": "Overdue check-in",
            "due_at": (datetime.now(UTC) - timedelta(days=1)).isoformat(),
        },
        headers=_hdr(owner, org_id),
    )

    summary = client.get("/api/v1/analytics/summary", headers=_hdr(owner, org_id))
    assert summary.status_code == 200
    body = summary.json()
    assert body["calls_and_recordings"]["total_calls"] == 1
    assert body["calls_and_recordings"]["total_talk_seconds"] is None
    assert body["calls_and_recordings"]["talk_time_status"] == "unavailable"
    assert body["tasks"]["overdue_tasks"] == 1

    # Employee cannot read org analytics or export CSV without permission (FR-RBAC-003)
    assert client.get("/api/v1/analytics/summary", headers=_hdr(rep, org_id)).status_code == 403
    assert client.get("/api/v1/analytics/export", headers=_hdr(rep, org_id)).status_code == 403

    # Owner export succeeds, neutralizes formula injection, and records an audit event
    exp = client.get("/api/v1/analytics/export", headers=_hdr(owner, org_id))
    assert exp.status_code == 200
    assert "'=CMD|calc" in exp.text

    audits = client.get("/api/v1/audit-events", headers=_hdr(owner, org_id)).json()["items"]
    assert any(a["action"] == "analytics.exported_csv" for a in audits)


def test_notifications_idempotency_preferences_failure_and_sse_isolation(
    client: TestClient, api_app: FastAPI
) -> None:
    owner_a = issue_test_jwt(sub="sub-notif-a", email="notifa@example.com")
    owner_b = issue_test_jwt(sub="sub-notif-b", email="notifb@example.com")

    org_a = client.post(
        "/api/v1/organizations",
        json={"name": "Notif Org A", "slug": "notif-org-a"},
        headers=_hdr(owner_a),
    ).json()["id"]
    org_b = client.post(
        "/api/v1/organizations",
        json={"name": "Notif Org B", "slug": "notif-org-b"},
        headers=_hdr(owner_b),
    ).json()["id"]

    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        m_a = s.scalar(
            select(OrganizationMembership).where(
                OrganizationMembership.organization_id == uuid.UUID(org_a)
            )
        )
        assert m_a is not None
        email_ok = ConsoleEmailProvider()
        n1, dup1 = emit_notification(
            s,
            organization_id=uuid.UUID(org_a),
            recipient_membership_id=m_a.id,
            event_type="recording.completed",
            title="Transcript Ready",
            body="Your call recording finished processing.",
            idempotency_key="notif-rec-1",
            resource_type="recording",
            resource_id="rec-1",
            email_provider=email_ok,
        )
        n2, dup2 = emit_notification(
            s,
            organization_id=uuid.UUID(org_a),
            recipient_membership_id=m_a.id,
            event_type="recording.completed",
            title="Transcript Ready",
            body="Your call recording finished processing.",
            idempotency_key="notif-rec-1",
            email_provider=email_ok,
        )
        assert dup1 is False
        assert dup2 is True
        assert n1.id == n2.id
        assert email_ok.sent_count == 1

        # Channel failure is preserved honestly (US-019 AC2)
        emit_notification(
            s,
            organization_id=uuid.UUID(org_a),
            recipient_membership_id=m_a.id,
            event_type="ai.approval_needed",
            title="Approval Needed",
            body="Review AI suggestion.",
            idempotency_key="notif-fail-1",
            email_provider=_FailingEmailProvider(),
        )
        failed_attempts = list(
            s.scalars(
                select(NotificationDeliveryAttempt).where(
                    NotificationDeliveryAttempt.status == "failed"
                )
            ).all()
        )
        assert len(failed_attempts) == 1
        s.commit()

    # Tenant A receives its notifications and SSE stream events
    list_a = client.get("/api/v1/notifications", headers=_hdr(owner_a, org_a)).json()
    assert list_a["total"] == 2
    first_id = list_a["items"][0]["id"]
    assert (
        client.post(
            f"/api/v1/notifications/{first_id}/read", headers=_hdr(owner_a, org_a)
        ).status_code
        == 200
    )

    sse_a = client.get("/api/v1/events/stream?after_seq=0", headers=_hdr(owner_a, org_a))
    assert sse_a.status_code == 200
    assert "event: recording.completed" in sse_a.text
    assert ": heartbeat" in sse_a.text

    # Reconnect with Last-Event-ID skips already-delivered events
    sse_replay = client.get(
        "/api/v1/events/stream",
        headers=_hdr(owner_a, org_a, **{"Last-Event-ID": "999999"}),
    )
    assert "event: recording.completed" not in sse_replay.text

    # Tenant B SSE stream MUST NOT receive any Tenant A events (TEN-008)
    sse_b = client.get("/api/v1/events/stream?after_seq=0", headers=_hdr(owner_b, org_b))
    assert "recording.completed" not in sse_b.text
    assert "ai.approval_needed" not in sse_b.text


def test_operational_usage_and_capacity_safeguard_enforcement(client: TestClient) -> None:
    owner = issue_test_jwt(sub="sub-ops-owner", email="opsowner@example.com")
    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Ops Org", "slug": "ops-org"},
        headers=_hdr(owner),
    ).json()["id"]

    # Usage endpoint reports tenant metering
    usage = client.get("/api/v1/operations/usage", headers=_hdr(owner, org_id))
    assert usage.status_code == 200
    assert usage.json()["capacity_policy"]["max_daily_uploads"] == 100

    # Simulate capacity limit exceeded (declared_bytes > default 50MB safeguard)
    over_limit = client.post(
        "/api/v1/recordings/upload-sessions",
        json={
            "filename": "huge.wav",
            "mime_type": "audio/wav",
            "declared_bytes": 60_000_000,
        },
        headers=_hdr(owner, org_id, **{"Idempotency-Key": "huge-1"}),
    )
    assert over_limit.status_code in {409, 429}
