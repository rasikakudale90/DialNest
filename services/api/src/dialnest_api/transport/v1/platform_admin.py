"""Isolated Platform Super Admin routes (no routine tenant business content access)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Literal

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.auth_dependencies import (
    AuthenticatedActor,
    get_db,
    require_super_admin,
)
from dialnest_api.application.organizations_service import (
    create_support_grant,
    set_organization_lifecycle_state,
)
from dialnest_api.core.errors import NotFoundError
from dialnest_api.infrastructure.models import Organization, PlatformSupportGrant

router = APIRouter(prefix="/platform", tags=["Platform Super Admin"])


class PlatformOrganizationSummary(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    lifecycle_state: str
    created_at: datetime


class UpdateOrgLifecycleRequest(BaseModel):
    lifecycle_state: Literal["pending_setup", "active", "suspended", "archived"]


class CreateSupportGrantRequest(BaseModel):
    organization_id: uuid.UUID
    reason_code: str = Field(min_length=2, max_length=64)
    reason_detail: str = Field(min_length=5, max_length=500)
    scope: Literal["metadata_only", "support_read"] = "metadata_only"
    duration_minutes: int = Field(default=60, ge=5, le=480)


class SupportGrantResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    reason_code: str
    scope: str
    expires_at: datetime
    revoked_at: datetime | None


@router.get("/organizations", response_model=list[PlatformOrganizationSummary])
def platform_list_organizations(
    _: AuthenticatedActor = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> list[PlatformOrganizationSummary]:
    rows = list(
        session.scalars(select(Organization).order_by(Organization.created_at.desc())).all()
    )
    return [
        PlatformOrganizationSummary(
            id=o.id,
            name=o.name,
            slug=o.slug,
            lifecycle_state=o.lifecycle_state,
            created_at=o.created_at,
        )
        for o in rows
    ]


@router.patch(
    "/organizations/{organization_id}/lifecycle", response_model=PlatformOrganizationSummary
)
def platform_update_lifecycle(
    organization_id: uuid.UUID,
    body: UpdateOrgLifecycleRequest,
    actor: AuthenticatedActor = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> PlatformOrganizationSummary:
    org = set_organization_lifecycle_state(
        session,
        super_admin=actor.user,
        organization_id=organization_id,
        lifecycle_state=body.lifecycle_state,
    )
    return PlatformOrganizationSummary(
        id=org.id,
        name=org.name,
        slug=org.slug,
        lifecycle_state=org.lifecycle_state,
        created_at=org.created_at,
    )


@router.post(
    "/support-grants",
    response_model=SupportGrantResponse,
    status_code=status.HTTP_201_CREATED,
)
def platform_create_support_grant(
    body: CreateSupportGrantRequest,
    actor: AuthenticatedActor = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> SupportGrantResponse:
    grant = create_support_grant(
        session,
        super_admin=actor.user,
        organization_id=body.organization_id,
        reason_code=body.reason_code,
        reason_detail=body.reason_detail,
        scope=body.scope,
        duration_minutes=body.duration_minutes,
    )
    return SupportGrantResponse(
        id=grant.id,
        organization_id=grant.organization_id,
        reason_code=grant.reason_code,
        scope=grant.scope,
        expires_at=grant.expires_at,
        revoked_at=grant.revoked_at,
    )


@router.post("/support-grants/{grant_id}/revoke", response_model=SupportGrantResponse)
def platform_revoke_support_grant(
    grant_id: uuid.UUID,
    actor: AuthenticatedActor = Depends(require_super_admin),
    session: Session = Depends(get_db),
) -> SupportGrantResponse:
    grant = session.scalar(select(PlatformSupportGrant).where(PlatformSupportGrant.id == grant_id))
    if grant is None:
        raise NotFoundError("Support grant not found.")
    grant.revoked_at = datetime.now(UTC)
    session.flush()
    record_audit_event(
        session,
        organization_id=grant.organization_id,
        actor_user_id=actor.user.id,
        actor_type="super_admin",
        action="platform.support_grant_revoked",
        resource_type="platform_support_grant",
        resource_id=str(grant.id),
    )
    return SupportGrantResponse(
        id=grant.id,
        organization_id=grant.organization_id,
        reason_code=grant.reason_code,
        scope=grant.scope,
        expires_at=grant.expires_at,
        revoked_at=grant.revoked_at,
    )
