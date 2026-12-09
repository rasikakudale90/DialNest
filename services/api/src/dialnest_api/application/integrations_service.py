"""Telephony/external integration connection management and webhook signature verification."""

from __future__ import annotations

import hashlib
import hmac
import time
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.core.errors import ConflictError, UnauthorizedError
from dialnest_api.infrastructure.models_ops import IntegrationConnection
from dialnest_api.infrastructure.tenancy import TenantContext

_WEBHOOK_MAX_SKEW_SECONDS = 300


def list_integration_connections(
    session: Session, *, organization_id: uuid.UUID
) -> list[IntegrationConnection]:
    return list(
        session.scalars(
            select(IntegrationConnection)
            .where(IntegrationConnection.organization_id == organization_id)
            .order_by(IntegrationConnection.provider)
        ).all()
    )


def upsert_integration_connection(
    session: Session,
    *,
    ctx: TenantContext,
    provider: str,
    display_name: str,
    is_enabled: bool,
    webhook_key_id: str | None = None,
    config_json: dict[str, Any] | None = None,
) -> IntegrationConnection:
    normalized = provider.strip().lower()
    conn = session.scalar(
        select(IntegrationConnection).where(
            IntegrationConnection.organization_id == ctx.organization_id,
            IntegrationConnection.provider == normalized,
        )
    )
    if conn is None:
        conn = IntegrationConnection(
            organization_id=ctx.organization_id,
            provider=normalized,
            display_name=display_name.strip(),
            is_enabled=is_enabled,
            webhook_key_id=webhook_key_id,
            config_json=config_json or {},
            updated_by_user_id=ctx.user_id,
        )
        session.add(conn)
    else:
        conn.display_name = display_name.strip()
        conn.is_enabled = is_enabled
        if webhook_key_id is not None:
            conn.webhook_key_id = webhook_key_id
        if config_json is not None:
            conn.config_json = config_json
        conn.updated_by_user_id = ctx.user_id
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="integration.connection_updated",
        resource_type="integration_connection",
        resource_id=str(conn.id),
        metadata={"provider": conn.provider, "is_enabled": conn.is_enabled},
    )
    return conn


def check_integration_enabled(
    session: Session, *, organization_id: uuid.UUID, provider: str
) -> None:
    conn = session.scalar(
        select(IntegrationConnection).where(
            IntegrationConnection.organization_id == organization_id,
            IntegrationConnection.provider == provider.strip().lower(),
        )
    )
    if conn is not None and not conn.is_enabled:
        raise ConflictError(
            f"Integration '{provider}' is disabled for this organization.",
            code="INTEGRATION_DISABLED",
        )


def verify_webhook_hmac_signature(
    *,
    raw_body: bytes,
    timestamp_header: str | None,
    signature_header: str | None,
    secret: str,
    now_epoch: float | None = None,
) -> None:
    """Verify X-DialNest-Timestamp (±300s) and X-DialNest-Signature HMAC-SHA256."""
    if not secret.strip():
        raise UnauthorizedError(
            "Webhook signing secret is not configured.", code="WEBHOOK_SECRET_MISSING"
        )
    if not timestamp_header or not signature_header:
        raise UnauthorizedError(
            "Missing webhook signature or timestamp header.", code="INVALID_WEBHOOK_SIGNATURE"
        )
    try:
        ts = float(timestamp_header.strip())
    except ValueError as exc:
        raise UnauthorizedError(
            "Invalid webhook timestamp header.", code="INVALID_WEBHOOK_TIMESTAMP"
        ) from exc

    now = now_epoch if now_epoch is not None else time.time()
    if abs(now - ts) > _WEBHOOK_MAX_SKEW_SECONDS:
        raise UnauthorizedError(
            "Webhook timestamp outside allowed replay window.", code="WEBHOOK_REPLAY_EXPIRED"
        )

    provided = signature_header.strip()
    if provided.lower().startswith("sha256="):
        provided = provided[7:]

    signed_payload = f"{timestamp_header.strip()}.".encode() + raw_body
    expected = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, provided):
        raise UnauthorizedError("Invalid webhook HMAC signature.", code="INVALID_WEBHOOK_SIGNATURE")
