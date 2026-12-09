"""Append-only audit logging and tenant-scoped audit queries."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from dialnest_api.core.logging import get_request_id, redact_mapping
from dialnest_api.infrastructure.models import AuditEvent


def record_audit_event(
    session: Session,
    *,
    organization_id: uuid.UUID | None,
    actor_user_id: uuid.UUID | None,
    actor_type: str = "user",
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    outcome: str = "success",
    source_channel: str = "api",
    metadata: dict[str, Any] | None = None,
) -> AuditEvent:
    """Persist an immutable, PII/secret-sanitized audit trail entry."""
    safe_meta = redact_mapping(metadata or {})
    event = AuditEvent(
        organization_id=organization_id,
        actor_user_id=actor_user_id,
        actor_type=actor_type,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        outcome=outcome,
        request_id=get_request_id(),
        source_channel=source_channel,
        metadata_json=safe_meta,
    )
    session.add(event)
    session.flush()
    return event


def list_tenant_audit_events(
    session: Session,
    *,
    organization_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
    action: str | None = None,
) -> tuple[list[AuditEvent], int]:
    """List audit events strictly scoped to one organization."""
    stmt = select(AuditEvent).where(AuditEvent.organization_id == organization_id)
    if action:
        stmt = stmt.where(AuditEvent.action == action)

    rows = list(
        session.scalars(
            stmt.order_by(desc(AuditEvent.created_at)).offset(offset).limit(limit)
        ).all()
    )
    total = len(list(session.scalars(stmt).all()))
    return rows, total
