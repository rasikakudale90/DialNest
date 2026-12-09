"""Governance routes for retention policies, legal holds, and recording deletion."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.application.governance_service import (
    execute_recording_deletion,
    get_or_create_retention_policy,
    list_deletion_requests,
    run_retention_sweep,
    set_recording_legal_hold,
    update_retention_policy,
)
from dialnest_api.core.config import Settings
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.storage import StorageAdapter, build_storage_adapter
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(prefix="/governance", tags=["Governance & Retention"])


def _get_storage(request: Request) -> StorageAdapter:
    override: StorageAdapter | None = getattr(request.app.state, "storage_adapter", None)
    if override is not None:
        return override
    settings: Settings = request.app.state.settings
    return build_storage_adapter(settings)


class UpdateRetentionPolicyRequest(BaseModel):
    recording_retention_days: int = Field(ge=1, le=3650)
    transcript_retention_days: int = Field(ge=1, le=3650)
    audit_retention_days: int = Field(ge=30, le=3650)
    legal_hold_enabled: bool = False


class LegalHoldRequest(BaseModel):
    hold: bool


@router.get("/retention-policy")
def get_retention_policy(
    ctx: TenantContext = Depends(require_permission(Permission.GOVERNANCE_AUDIT_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    policy = get_or_create_retention_policy(session, organization_id=ctx.organization_id)
    return {
        "organization_id": str(policy.organization_id),
        "recording_retention_days": policy.recording_retention_days,
        "transcript_retention_days": policy.transcript_retention_days,
        "audit_retention_days": policy.audit_retention_days,
        "legal_hold_enabled": policy.legal_hold_enabled,
    }


@router.put("/retention-policy")
def put_retention_policy(
    body: UpdateRetentionPolicyRequest,
    ctx: TenantContext = Depends(require_permission(Permission.GOVERNANCE_RETENTION_MANAGE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    policy = update_retention_policy(
        session,
        ctx=ctx,
        recording_retention_days=body.recording_retention_days,
        transcript_retention_days=body.transcript_retention_days,
        audit_retention_days=body.audit_retention_days,
        legal_hold_enabled=body.legal_hold_enabled,
    )
    return {
        "organization_id": str(policy.organization_id),
        "recording_retention_days": policy.recording_retention_days,
        "transcript_retention_days": policy.transcript_retention_days,
        "audit_retention_days": policy.audit_retention_days,
        "legal_hold_enabled": policy.legal_hold_enabled,
    }


@router.post("/recordings/{recording_id}/legal-hold")
def post_recording_legal_hold(
    recording_id: uuid.UUID,
    body: LegalHoldRequest,
    ctx: TenantContext = Depends(require_permission(Permission.GOVERNANCE_RETENTION_MANAGE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rec = set_recording_legal_hold(session, ctx=ctx, recording_id=recording_id, hold=body.hold)
    return {"recording_id": str(rec.id), "retention_state": rec.retention_state}


@router.post("/recordings/{recording_id}/delete")
def post_delete_recording(
    recording_id: uuid.UUID,
    request: Request,
    ctx: TenantContext = Depends(require_permission(Permission.RECORDING_DELETE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    storage = _get_storage(request)
    req = execute_recording_deletion(session, ctx=ctx, storage=storage, recording_id=recording_id)
    return {
        "deletion_request_id": str(req.id),
        "target_id": str(req.target_id),
        "status": req.status,
        "block_reason": req.block_reason,
        "deleted_artifacts_summary": req.deleted_artifacts_summary,
    }


@router.post("/retention-sweep")
def post_retention_sweep(
    request: Request,
    ctx: TenantContext = Depends(require_permission(Permission.GOVERNANCE_RETENTION_MANAGE.value)),
    session: Session = Depends(get_db),
) -> dict[str, int]:
    """Run retention expiration sweep for the active organization while honoring legal holds."""
    storage = _get_storage(request)
    return run_retention_sweep(
        session,
        storage=storage,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
    )


@router.get("/deletion-requests")
def get_deletion_requests(
    ctx: TenantContext = Depends(require_permission(Permission.GOVERNANCE_AUDIT_READ.value)),
    session: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = list_deletion_requests(session, organization_id=ctx.organization_id)
    return [
        {
            "id": str(r.id),
            "target_type": r.target_type,
            "target_id": str(r.target_id),
            "status": r.status,
            "block_reason": r.block_reason,
            "deleted_artifacts_summary": r.deleted_artifacts_summary,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
