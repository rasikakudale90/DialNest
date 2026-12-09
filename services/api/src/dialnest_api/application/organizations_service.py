"""Application services for organizations, hierarchy, onboarding, RBAC, and platform admin."""

from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import UTC, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.core.errors import ConflictError, ForbiddenError, NotFoundError
from dialnest_api.domain.rbac_catalogue import (
    SYSTEM_ROLE_DEFINITIONS,
    AccessScope,
    validate_custom_role_ceiling,
)
from dialnest_api.infrastructure.models import (
    Invitation,
    MembershipRole,
    Organization,
    OrganizationMembership,
    PlatformSupportGrant,
    Role,
    RolePermission,
    Team,
    User,
)
from dialnest_api.infrastructure.tenancy import TenantContext


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _generate_connect_code(slug: str) -> str:
    prefix = "".join(ch for ch in slug.upper() if ch.isalnum())[:4] or "DLN"
    suffix = secrets.token_hex(2).upper()
    return f"{prefix}-{suffix}"


def _provision_system_roles(session: Session, organization_id: uuid.UUID) -> dict[str, Role]:
    roles_by_slug: dict[str, Role] = {}
    for slug, (name, scope, perms) in SYSTEM_ROLE_DEFINITIONS.items():
        role = Role(
            organization_id=organization_id,
            name=name,
            slug=slug,
            is_system=True,
            default_scope=scope.value,
        )
        session.add(role)
        session.flush()
        for perm_key in sorted(perms):
            session.add(
                RolePermission(
                    organization_id=organization_id,
                    role_id=role.id,
                    permission_key=perm_key,
                    effect="allow",
                )
            )
        roles_by_slug[slug] = role
    return roles_by_slug


def create_organization_for_owner(
    session: Session,
    *,
    owner: User,
    name: str,
    slug: str,
    locale: str = "en-IN",
    timezone: str = "Asia/Kolkata",
) -> tuple[Organization, OrganizationMembership]:
    """Self-register a brand-new isolated organization and assign the creator as Owner."""
    normalized_slug = slug.strip().lower()
    existing = session.scalar(select(Organization).where(Organization.slug == normalized_slug))
    if existing is not None:
        raise ConflictError("An organization with this slug already exists.")

    org = Organization(
        name=name.strip(),
        slug=normalized_slug,
        lifecycle_state="active",
        owner_user_id=owner.id,
        locale=locale,
        timezone=timezone,
        country_code="IN",
        device_connect_code=_generate_connect_code(normalized_slug),
    )
    session.add(org)
    session.flush()

    roles = _provision_system_roles(session, org.id)
    membership = OrganizationMembership(
        organization_id=org.id,
        user_id=owner.id,
        status="active",
    )
    session.add(membership)
    session.flush()

    session.add(
        MembershipRole(
            organization_id=org.id,
            membership_id=membership.id,
            role_id=roles["owner"].id,
        )
    )
    record_audit_event(
        session,
        organization_id=org.id,
        actor_user_id=owner.id,
        action="organization.created",
        resource_type="organization",
        resource_id=str(org.id),
        metadata={"slug": org.slug, "locale": org.locale, "timezone": org.timezone},
    )
    return org, membership


def list_user_organizations(session: Session, *, user_id: uuid.UUID) -> list[Organization]:
    """Return active organizations where the user holds an active membership."""
    return list(
        session.scalars(
            select(Organization)
            .join(
                OrganizationMembership,
                OrganizationMembership.organization_id == Organization.id,
            )
            .where(
                OrganizationMembership.user_id == user_id,
                OrganizationMembership.status == "active",
                Organization.lifecycle_state == "active",
            )
            .order_by(Organization.name)
        ).all()
    )


def update_organization_settings(
    session: Session,
    *,
    ctx: TenantContext,
    name: str | None = None,
    locale: str | None = None,
    timezone: str | None = None,
    working_days: list[str] | None = None,
    working_start_time: time | None = None,
    working_end_time: time | None = None,
) -> Organization:
    org = session.scalar(select(Organization).where(Organization.id == ctx.organization_id))
    if org is None:
        raise NotFoundError("Organization not found.")

    if name is not None:
        org.name = name.strip()
    if locale is not None:
        org.locale = locale.strip()
    if timezone is not None:
        org.timezone = timezone.strip()
    if working_days is not None:
        org.working_days = working_days
    if working_start_time is not None:
        org.working_start_time = working_start_time
    if working_end_time is not None:
        org.working_end_time = working_end_time

    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="organization.updated",
        resource_type="organization",
        resource_id=str(org.id),
        metadata={"locale": org.locale, "timezone": org.timezone},
    )
    return org


def create_team(
    session: Session,
    *,
    ctx: TenantContext,
    name: str,
    unit_type: str = "team",
    parent_team_id: uuid.UUID | None = None,
) -> Team:
    if parent_team_id is not None:
        parent = session.scalar(
            select(Team).where(
                Team.id == parent_team_id,
                Team.organization_id == ctx.organization_id,
            )
        )
        if parent is None:
            raise NotFoundError("Parent team not found in active organization.")

    duplicate = session.scalar(
        select(Team).where(
            Team.organization_id == ctx.organization_id,
            Team.name == name.strip(),
        )
    )
    if duplicate is not None:
        raise ConflictError("A team with this name already exists in the organization.")

    team = Team(
        organization_id=ctx.organization_id,
        name=name.strip(),
        unit_type=unit_type,
        parent_team_id=parent_team_id,
    )
    session.add(team)
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="hierarchy.team_created",
        resource_type="team",
        resource_id=str(team.id),
        metadata={"name": team.name, "unit_type": team.unit_type},
    )
    return team


def update_team(
    session: Session,
    *,
    ctx: TenantContext,
    team_id: uuid.UUID,
    name: str | None = None,
    parent_team_id: uuid.UUID | None = None,
    clear_parent: bool = False,
) -> Team:
    team = session.scalar(
        select(Team).where(Team.id == team_id, Team.organization_id == ctx.organization_id)
    )
    if team is None:
        raise NotFoundError("Team not found.")

    if clear_parent:
        team.parent_team_id = None
    elif parent_team_id is not None:
        if parent_team_id == team.id:
            raise ConflictError("A team cannot be its own parent.")
        parent = session.scalar(
            select(Team).where(
                Team.id == parent_team_id, Team.organization_id == ctx.organization_id
            )
        )
        if parent is None:
            raise NotFoundError("Parent team not found in active organization.")
        # Cycle check walking upwards
        cursor: uuid.UUID | None = parent.parent_team_id
        while cursor is not None:
            if cursor == team.id:
                raise ConflictError("Hierarchy cycle detected.")
            ancestor = session.scalar(
                select(Team).where(Team.id == cursor, Team.organization_id == ctx.organization_id)
            )
            cursor = ancestor.parent_team_id if ancestor else None
        team.parent_team_id = parent_team_id

    if name is not None:
        team.name = name.strip()

    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="hierarchy.team_updated",
        resource_type="team",
        resource_id=str(team.id),
        metadata={"name": team.name},
    )
    return team


def create_custom_role(
    session: Session,
    *,
    ctx: TenantContext,
    name: str,
    slug: str,
    default_scope: AccessScope,
    permissions: list[str],
) -> Role:
    violations = validate_custom_role_ceiling(
        creator_permissions=ctx.effective_permissions,
        creator_scope=ctx.effective_scope,
        requested_permissions=set(permissions),
        requested_scope=default_scope,
    )
    if violations:
        raise ForbiddenError(" ".join(violations))

    normalized_slug = slug.strip().lower()
    existing = session.scalar(
        select(Role).where(
            Role.organization_id == ctx.organization_id,
            Role.slug == normalized_slug,
        )
    )
    if existing is not None:
        raise ConflictError("Role slug already exists in this organization.")

    role = Role(
        organization_id=ctx.organization_id,
        name=name.strip(),
        slug=normalized_slug,
        is_system=False,
        default_scope=default_scope.value,
        created_by_user_id=ctx.user_id,
    )
    session.add(role)
    session.flush()

    for perm_key in sorted(set(permissions)):
        session.add(
            RolePermission(
                organization_id=ctx.organization_id,
                role_id=role.id,
                permission_key=perm_key,
                effect="allow",
            )
        )

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="rbac.role_created",
        resource_type="role",
        resource_id=str(role.id),
        metadata={"slug": role.slug, "scope": role.default_scope, "count": len(set(permissions))},
    )
    return role


def assign_roles_to_membership(
    session: Session,
    *,
    ctx: TenantContext,
    membership_id: uuid.UUID,
    role_ids: list[uuid.UUID],
) -> OrganizationMembership:
    membership = session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.id == membership_id,
            OrganizationMembership.organization_id == ctx.organization_id,
        )
    )
    if membership is None:
        raise NotFoundError("Membership not found.")

    if not role_ids:
        raise ConflictError("At least one role must be assigned.")

    target_roles = list(
        session.scalars(
            select(Role).where(
                Role.organization_id == ctx.organization_id,
                Role.id.in_(role_ids),
            )
        ).all()
    )
    if len(target_roles) != len(set(role_ids)):
        raise NotFoundError("One or more roles were not found in this organization.")

    # Enforce creator ceiling on assigned roles as well (BR-02)
    for role in target_roles:
        role_perm_keys = set(
            session.scalars(
                select(RolePermission.permission_key).where(
                    RolePermission.role_id == role.id,
                    RolePermission.effect == "allow",
                )
            ).all()
        )
        violations = validate_custom_role_ceiling(
            creator_permissions=ctx.effective_permissions,
            creator_scope=ctx.effective_scope,
            requested_permissions=role_perm_keys,
            requested_scope=AccessScope(role.default_scope),
        )
        if violations:
            raise ForbiddenError(" ".join(violations))

    existing_links = list(
        session.scalars(
            select(MembershipRole).where(MembershipRole.membership_id == membership.id)
        ).all()
    )
    for link in existing_links:
        session.delete(link)
    session.flush()

    for rid in set(role_ids):
        session.add(
            MembershipRole(
                organization_id=ctx.organization_id,
                membership_id=membership.id,
                role_id=rid,
            )
        )

    membership.token_valid_after = datetime.now(UTC)
    session.flush()
    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="rbac.membership_roles_updated",
        resource_type="organization_membership",
        resource_id=str(membership.id),
        metadata={"role_ids": [str(r) for r in set(role_ids)]},
    )
    return membership


def create_invitation(
    session: Session,
    *,
    ctx: TenantContext,
    email: str,
    role_id: uuid.UUID,
    team_id: uuid.UUID | None = None,
    expires_in_hours: int = 72,
) -> tuple[Invitation, str]:
    if ctx.membership_id is None:
        raise ForbiddenError("Invitations require an active organization membership.")

    role = session.scalar(
        select(Role).where(Role.id == role_id, Role.organization_id == ctx.organization_id)
    )
    if role is None:
        raise NotFoundError("Invited role not found in this organization.")

    if team_id is not None:
        team = session.scalar(
            select(Team).where(Team.id == team_id, Team.organization_id == ctx.organization_id)
        )
        if team is None:
            raise NotFoundError("Invited team not found in this organization.")

    raw_token = secrets.token_urlsafe(32)
    invitation = Invitation(
        organization_id=ctx.organization_id,
        email=email.strip().lower(),
        invited_by_membership_id=ctx.membership_id,
        role_id=role.id,
        team_id=team_id,
        token_hash=_hash_token(raw_token),
        status="pending",
        expires_at=datetime.now(UTC) + timedelta(hours=expires_in_hours),
    )
    session.add(invitation)
    session.flush()

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="membership.invitation_created",
        resource_type="invitation",
        resource_id=str(invitation.id),
        metadata={"role_id": str(role.id)},
    )
    return invitation, raw_token


def accept_invitation(
    session: Session,
    *,
    user: User,
    raw_token: str,
) -> OrganizationMembership:
    invitation = session.scalar(
        select(Invitation).where(Invitation.token_hash == _hash_token(raw_token.strip()))
    )
    if invitation is None:
        raise NotFoundError("Invitation not found.")

    if invitation.email.lower() != user.email.lower():
        raise ForbiddenError("This invitation is not intended for your account.")

    if invitation.status != "pending":
        raise ConflictError(f"Invitation cannot be accepted (status: {invitation.status}).")

    expires_at = invitation.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at <= datetime.now(UTC):
        invitation.status = "expired"
        session.flush()
        raise ConflictError("Invitation has expired.")

    org = session.scalar(select(Organization).where(Organization.id == invitation.organization_id))
    if org is None or org.lifecycle_state != "active":
        raise ForbiddenError("Target organization is not active.")

    existing_member = session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == invitation.organization_id,
            OrganizationMembership.user_id == user.id,
        )
    )
    if existing_member is not None:
        raise ConflictError("User is already a member of this organization.")

    membership = OrganizationMembership(
        organization_id=invitation.organization_id,
        user_id=user.id,
        team_id=invitation.team_id,
        status="active",
    )
    session.add(membership)
    session.flush()

    session.add(
        MembershipRole(
            organization_id=invitation.organization_id,
            membership_id=membership.id,
            role_id=invitation.role_id,
        )
    )
    invitation.status = "accepted"
    invitation.accepted_at = datetime.now(UTC)
    session.flush()

    record_audit_event(
        session,
        organization_id=invitation.organization_id,
        actor_user_id=user.id,
        action="membership.invitation_accepted",
        resource_type="organization_membership",
        resource_id=str(membership.id),
        metadata={"invitation_id": str(invitation.id)},
    )
    return membership


def update_membership_status(
    session: Session,
    *,
    ctx: TenantContext,
    membership_id: uuid.UUID,
    status: str,
    team_id: uuid.UUID | None = None,
    reports_to_membership_id: uuid.UUID | None = None,
) -> OrganizationMembership:
    membership = session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.id == membership_id,
            OrganizationMembership.organization_id == ctx.organization_id,
        )
    )
    if membership is None:
        raise NotFoundError("Membership not found.")

    if status not in {"active", "suspended", "deactivated"}:
        raise ConflictError("Invalid membership status.")

    if team_id is not None:
        team = session.scalar(
            select(Team).where(Team.id == team_id, Team.organization_id == ctx.organization_id)
        )
        if team is None:
            raise NotFoundError("Target team not found in active organization.")
        membership.team_id = team_id

    if reports_to_membership_id is not None:
        if reports_to_membership_id == membership.id:
            raise ConflictError("A member cannot report to themselves.")
        mgr = session.scalar(
            select(OrganizationMembership).where(
                OrganizationMembership.id == reports_to_membership_id,
                OrganizationMembership.organization_id == ctx.organization_id,
            )
        )
        if mgr is None:
            raise NotFoundError("Reporting manager membership not found.")
        membership.reports_to_membership_id = reports_to_membership_id

    prev_status = membership.status
    membership.status = status
    if status != prev_status and status in {"suspended", "deactivated"}:
        membership.token_valid_after = datetime.now(UTC)
    session.flush()

    record_audit_event(
        session,
        organization_id=ctx.organization_id,
        actor_user_id=ctx.user_id,
        action="membership.updated",
        resource_type="organization_membership",
        resource_id=str(membership.id),
        metadata={"previous_status": prev_status, "new_status": status},
    )
    return membership


def set_organization_lifecycle_state(
    session: Session,
    *,
    super_admin: User,
    organization_id: uuid.UUID,
    lifecycle_state: str,
) -> Organization:
    if lifecycle_state not in {"pending_setup", "active", "suspended", "archived"}:
        raise ConflictError("Invalid organization lifecycle state.")

    org = session.scalar(select(Organization).where(Organization.id == organization_id))
    if org is None:
        raise NotFoundError("Organization not found.")

    prev_state = org.lifecycle_state
    org.lifecycle_state = lifecycle_state
    session.flush()

    record_audit_event(
        session,
        organization_id=org.id,
        actor_user_id=super_admin.id,
        actor_type="super_admin",
        action="platform.organization_lifecycle_changed",
        resource_type="organization",
        resource_id=str(org.id),
        metadata={"previous_state": prev_state, "new_state": lifecycle_state},
    )
    return org


def create_support_grant(
    session: Session,
    *,
    super_admin: User,
    organization_id: uuid.UUID,
    reason_code: str,
    reason_detail: str,
    scope: str = "metadata_only",
    duration_minutes: int = 60,
) -> PlatformSupportGrant:
    org = session.scalar(select(Organization).where(Organization.id == organization_id))
    if org is None:
        raise NotFoundError("Organization not found.")

    grant = PlatformSupportGrant(
        organization_id=organization_id,
        super_admin_user_id=super_admin.id,
        approved_by_user_id=super_admin.id,
        reason_code=reason_code.strip(),
        reason_detail=reason_detail.strip(),
        scope=scope,
        expires_at=datetime.now(UTC) + timedelta(minutes=duration_minutes),
    )
    session.add(grant)
    session.flush()

    record_audit_event(
        session,
        organization_id=organization_id,
        actor_user_id=super_admin.id,
        actor_type="super_admin",
        action="platform.support_grant_created",
        resource_type="platform_support_grant",
        resource_id=str(grant.id),
        metadata={"reason_code": grant.reason_code, "scope": grant.scope},
    )
    return grant
