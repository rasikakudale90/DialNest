"""Organization onboarding and workspace settings routes."""

from __future__ import annotations

import uuid
from datetime import time

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import (
    AuthenticatedActor,
    get_current_actor,
    get_db,
    require_permission,
)
from dialnest_api.application.organizations_service import (
    create_organization_for_owner,
    list_user_organizations,
    update_organization_settings,
)
from dialnest_api.core.errors import NotFoundError
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.models import Organization
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(prefix="/organizations", tags=["Organizations"])


class CreateOrganizationRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-]+$")
    locale: str = Field(default="en-IN", max_length=24)
    timezone: str = Field(default="Asia/Kolkata", max_length=64)


class UpdateOrganizationRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    locale: str | None = Field(default=None, max_length=24)
    timezone: str | None = Field(default=None, max_length=64)
    working_days: list[str] | None = None
    working_start_time: time | None = None
    working_end_time: time | None = None


class OrganizationResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    lifecycle_state: str
    locale: str
    timezone: str
    country_code: str
    working_days: list[str]
    working_start_time: time
    working_end_time: time
    device_connect_code: str | None


def _to_org_response(org: Organization) -> OrganizationResponse:
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        slug=org.slug,
        lifecycle_state=org.lifecycle_state,
        locale=org.locale,
        timezone=org.timezone,
        country_code=org.country_code,
        working_days=org.working_days,
        working_start_time=org.working_start_time,
        working_end_time=org.working_end_time,
        device_connect_code=org.device_connect_code,
    )


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_organization(
    body: CreateOrganizationRequest,
    actor: AuthenticatedActor = Depends(get_current_actor),
    session: Session = Depends(get_db),
) -> OrganizationResponse:
    """Self-register a new isolated tenant workspace."""
    org, _ = create_organization_for_owner(
        session,
        owner=actor.user,
        name=body.name,
        slug=body.slug,
        locale=body.locale,
        timezone=body.timezone,
    )
    return _to_org_response(org)


@router.get("/mine", response_model=list[OrganizationResponse])
def get_my_organizations(
    actor: AuthenticatedActor = Depends(get_current_actor),
    session: Session = Depends(get_db),
) -> list[OrganizationResponse]:
    """List organizations where the caller holds an active membership."""
    orgs = list_user_organizations(session, user_id=actor.user.id)
    return [_to_org_response(o) for o in orgs]


@router.get("/current", response_model=OrganizationResponse)
def get_current_organization(
    ctx: TenantContext = Depends(require_permission(Permission.ORG_READ.value)),
    session: Session = Depends(get_db),
) -> OrganizationResponse:
    org = session.scalar(select(Organization).where(Organization.id == ctx.organization_id))
    if org is None:
        raise NotFoundError("Organization not found.")
    return _to_org_response(org)


@router.patch("/current", response_model=OrganizationResponse)
def patch_current_organization(
    body: UpdateOrganizationRequest,
    ctx: TenantContext = Depends(require_permission(Permission.ORG_UPDATE.value)),
    session: Session = Depends(get_db),
) -> OrganizationResponse:
    org = update_organization_settings(
        session,
        ctx=ctx,
        name=body.name,
        locale=body.locale,
        timezone=body.timezone,
        working_days=body.working_days,
        working_start_time=body.working_start_time,
        working_end_time=body.working_end_time,
    )
    return _to_org_response(org)
