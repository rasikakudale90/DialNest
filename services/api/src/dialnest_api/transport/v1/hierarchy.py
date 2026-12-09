"""Organization hierarchy, memberships, and invitation routes."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.application.auth_dependencies import (
    AuthenticatedActor,
    get_current_actor,
    get_db,
    require_permission,
)
from dialnest_api.application.organizations_service import (
    accept_invitation,
    create_invitation,
    create_team,
    update_membership_status,
    update_team,
)
from dialnest_api.core.errors import NotFoundError
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.models import Invitation, OrganizationMembership, Team
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(tags=["Hierarchy & Memberships"])


class CreateTeamRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    unit_type: Literal["business_unit", "region", "branch", "team"] = "team"
    parent_team_id: uuid.UUID | None = None


class UpdateTeamRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    parent_team_id: uuid.UUID | None = None
    clear_parent: bool = False


class TeamResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    name: str
    unit_type: str
    parent_team_id: uuid.UUID | None


class CreateInvitationRequest(BaseModel):
    email: str = Field(min_length=5, max_length=320, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    role_id: uuid.UUID
    team_id: uuid.UUID | None = None
    expires_in_hours: int = Field(default=72, ge=1, le=720)


class InvitationCreatedResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    email: str
    role_id: uuid.UUID
    team_id: uuid.UUID | None
    status: str
    expires_at: datetime
    invite_token: str


class AcceptInvitationRequest(BaseModel):
    token: str = Field(min_length=10)


class MembershipResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    user_id: uuid.UUID
    team_id: uuid.UUID | None
    reports_to_membership_id: uuid.UUID | None
    status: str


class UpdateMembershipRequest(BaseModel):
    status: Literal["active", "suspended", "deactivated"]
    team_id: uuid.UUID | None = None
    reports_to_membership_id: uuid.UUID | None = None


@router.get("/teams", response_model=list[TeamResponse])
def list_teams(
    ctx: TenantContext = Depends(require_permission(Permission.HIERARCHY_READ.value)),
    session: Session = Depends(get_db),
) -> list[TeamResponse]:
    rows = list(
        session.scalars(
            select(Team).where(Team.organization_id == ctx.organization_id).order_by(Team.name)
        ).all()
    )
    return [
        TeamResponse(
            id=t.id,
            organization_id=t.organization_id,
            name=t.name,
            unit_type=t.unit_type,
            parent_team_id=t.parent_team_id,
        )
        for t in rows
    ]


@router.post("/teams", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
def post_team(
    body: CreateTeamRequest,
    ctx: TenantContext = Depends(require_permission(Permission.HIERARCHY_MANAGE.value)),
    session: Session = Depends(get_db),
) -> TeamResponse:
    team = create_team(
        session,
        ctx=ctx,
        name=body.name,
        unit_type=body.unit_type,
        parent_team_id=body.parent_team_id,
    )
    return TeamResponse(
        id=team.id,
        organization_id=team.organization_id,
        name=team.name,
        unit_type=team.unit_type,
        parent_team_id=team.parent_team_id,
    )


@router.patch("/teams/{team_id}", response_model=TeamResponse)
def patch_team(
    team_id: uuid.UUID,
    body: UpdateTeamRequest,
    ctx: TenantContext = Depends(require_permission(Permission.HIERARCHY_MANAGE.value)),
    session: Session = Depends(get_db),
) -> TeamResponse:
    team = update_team(
        session,
        ctx=ctx,
        team_id=team_id,
        name=body.name,
        parent_team_id=body.parent_team_id,
        clear_parent=body.clear_parent,
    )
    return TeamResponse(
        id=team.id,
        organization_id=team.organization_id,
        name=team.name,
        unit_type=team.unit_type,
        parent_team_id=team.parent_team_id,
    )


@router.get("/invitations")
def list_invitations(
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: TenantContext = Depends(require_permission(Permission.MEMBER_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, object]:
    stmt = select(Invitation).where(Invitation.organization_id == ctx.organization_id)
    if status_filter:
        stmt = stmt.where(Invitation.status == status_filter)
    rows = list(session.scalars(stmt.order_by(desc(Invitation.created_at))).all())
    page = rows[offset : offset + limit]
    return {
        "items": [
            {
                "id": str(inv.id),
                "organization_id": str(inv.organization_id),
                "email": inv.email,
                "role_id": str(inv.role_id),
                "team_id": str(inv.team_id) if inv.team_id else None,
                "status": inv.status,
                "expires_at": inv.expires_at.isoformat(),
                "created_at": inv.created_at.isoformat(),
            }
            for inv in page
        ],
        "total": len(rows),
        "limit": limit,
        "offset": offset,
    }


@router.post(
    "/invitations",
    response_model=InvitationCreatedResponse,
    status_code=status.HTTP_201_CREATED,
)
def post_invitation(
    body: CreateInvitationRequest,
    ctx: TenantContext = Depends(require_permission(Permission.MEMBER_INVITE.value)),
    session: Session = Depends(get_db),
) -> InvitationCreatedResponse:
    inv, raw_token = create_invitation(
        session,
        ctx=ctx,
        email=str(body.email),
        role_id=body.role_id,
        team_id=body.team_id,
        expires_in_hours=body.expires_in_hours,
    )
    return InvitationCreatedResponse(
        id=inv.id,
        organization_id=inv.organization_id,
        email=inv.email,
        role_id=inv.role_id,
        team_id=inv.team_id,
        status=inv.status,
        expires_at=inv.expires_at,
        invite_token=raw_token,
    )


@router.post("/invitations/accept", response_model=MembershipResponse)
def post_accept_invitation(
    body: AcceptInvitationRequest,
    actor: AuthenticatedActor = Depends(get_current_actor),
    session: Session = Depends(get_db),
) -> MembershipResponse:
    membership = accept_invitation(session, user=actor.user, raw_token=body.token)
    return MembershipResponse(
        id=membership.id,
        organization_id=membership.organization_id,
        user_id=membership.user_id,
        team_id=membership.team_id,
        reports_to_membership_id=membership.reports_to_membership_id,
        status=membership.status,
    )


@router.post("/invitations/{invitation_id}/revoke", status_code=status.HTTP_200_OK)
def revoke_invitation(
    invitation_id: uuid.UUID,
    ctx: TenantContext = Depends(require_permission(Permission.MEMBER_INVITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, str]:
    inv = session.scalar(
        select(Invitation).where(
            Invitation.id == invitation_id,
            Invitation.organization_id == ctx.organization_id,
        )
    )
    if inv is None:
        raise NotFoundError("Invitation not found.")
    inv.status = "revoked"
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="membership.invitation_revoked",
        resource_type="invitation",
        resource_id=str(inv.id),
    )
    return {"status": "revoked"}


@router.get("/memberships", response_model=list[MembershipResponse])
def list_memberships(
    ctx: TenantContext = Depends(require_permission(Permission.MEMBER_READ.value)),
    session: Session = Depends(get_db),
) -> list[MembershipResponse]:
    stmt = select(OrganizationMembership).where(
        OrganizationMembership.organization_id == ctx.organization_id
    )
    if ctx.visible_membership_ids and ctx.effective_scope.value != "organization":
        stmt = stmt.where(OrganizationMembership.id.in_(ctx.visible_membership_ids))
    rows = list(session.scalars(stmt).all())
    return [
        MembershipResponse(
            id=m.id,
            organization_id=m.organization_id,
            user_id=m.user_id,
            team_id=m.team_id,
            reports_to_membership_id=m.reports_to_membership_id,
            status=m.status,
        )
        for m in rows
    ]


@router.patch("/memberships/{membership_id}", response_model=MembershipResponse)
def patch_membership(
    membership_id: uuid.UUID,
    body: UpdateMembershipRequest,
    ctx: TenantContext = Depends(require_permission(Permission.MEMBER_MANAGE.value)),
    session: Session = Depends(get_db),
) -> MembershipResponse:
    m = update_membership_status(
        session,
        ctx=ctx,
        membership_id=membership_id,
        status=body.status,
        team_id=body.team_id,
        reports_to_membership_id=body.reports_to_membership_id,
    )
    return MembershipResponse(
        id=m.id,
        organization_id=m.organization_id,
        user_id=m.user_id,
        team_id=m.team_id,
        reports_to_membership_id=m.reports_to_membership_id,
        status=m.status,
    )
