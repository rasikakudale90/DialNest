"""Tenant-scoped audit trail query endpoint."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import list_tenant_audit_events
from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(prefix="/audit-events", tags=["Governance & Audit"])


class AuditEventItem(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID | None
    actor_user_id: uuid.UUID | None
    actor_type: str
    action: str
    resource_type: str
    resource_id: str | None
    outcome: str
    request_id: str
    source_channel: str
    metadata: dict[str, Any]
    created_at: datetime


class AuditEventPage(BaseModel):
    items: list[AuditEventItem]
    total: int
    limit: int
    offset: int


@router.get("", response_model=AuditEventPage)
def get_audit_events(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    action: str | None = Query(default=None),
    ctx: TenantContext = Depends(require_permission(Permission.GOVERNANCE_AUDIT_READ.value)),
    session: Session = Depends(get_db),
) -> AuditEventPage:
    rows, total = list_tenant_audit_events(
        session,
        organization_id=ctx.organization_id,
        limit=limit,
        offset=offset,
        action=action,
    )
    return AuditEventPage(
        items=[
            AuditEventItem(
                id=e.id,
                organization_id=e.organization_id,
                actor_user_id=e.actor_user_id,
                actor_type=e.actor_type,
                action=e.action,
                resource_type=e.resource_type,
                resource_id=e.resource_id,
                outcome=e.outcome,
                request_id=e.request_id,
                source_channel=e.source_channel,
                metadata=e.metadata_json,
                created_at=e.created_at,
            )
            for e in rows
        ],
        total=total,
        limit=limit,
        offset=offset,
    )
