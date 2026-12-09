"""Tenant operational usage metering and Super Admin queue health routes."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.auth_dependencies import (
    AuthenticatedActor,
    get_db,
    require_permission,
    require_super_admin,
)
from dialnest_api.application.operations_service import (
    get_or_create_capacity_policy,
    get_platform_operations_overview,
    get_tenant_usage_summary,
)
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(tags=["Operations & Capacity"])


class UpdateCapacityPolicyRequest(BaseModel):
    max_monthly_audio_minutes: int = Field(ge=1, le=1_000_000)
    max_daily_uploads: int = Field(ge=1, le=100_000)
    max_file_bytes: int = Field(ge=1024, le=524_288_000)
    is_upload_paused: bool = False


@router.get("/operations/usage")
def get_usage(
    ctx: TenantContext = Depends(require_permission(Permission.ORG_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    return get_tenant_usage_summary(session, organization_id=ctx.organization_id)


@router.put("/platform/organizations/{organization_id}/capacity-policy")
def put_tenant_capacity_policy(
    organization_id: uuid.UUID,
    body: UpdateCapacityPolicyRequest,
    actor: AuthenticatedActor = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    policy = get_or_create_capacity_policy(session, organization_id=organization_id)
    policy.max_monthly_audio_minutes = body.max_monthly_audio_minutes
    policy.max_daily_uploads = body.max_daily_uploads
    policy.max_file_bytes = body.max_file_bytes
    policy.is_upload_paused = body.is_upload_paused
    session.flush()
    record_audit_event(
        session,
        organization_id=organization_id,
        actor_user_id=actor.user.id,
        actor_type="super_admin",
        action="operations.capacity_policy_updated",
        resource_type="tenant_capacity_policy",
        resource_id=str(policy.id),
        metadata={"is_upload_paused": policy.is_upload_paused},
    )
    return {
        "organization_id": str(organization_id),
        "max_monthly_audio_minutes": policy.max_monthly_audio_minutes,
        "max_daily_uploads": policy.max_daily_uploads,
        "max_file_bytes": policy.max_file_bytes,
        "is_upload_paused": policy.is_upload_paused,
    }


@router.get("/platform/operations/overview")
def get_platform_ops(
    _: AuthenticatedActor = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    return get_platform_operations_overview(session)
