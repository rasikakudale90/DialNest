"""FastAPI dependencies for server-side authentication, tenant resolution, and RBAC."""

from __future__ import annotations

import uuid
from collections.abc import Callable, Generator
from dataclasses import dataclass
from datetime import UTC, datetime

from fastapi import Depends, Header, Request
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from dialnest_api.application.audit_service import record_audit_event
from dialnest_api.core.config import Settings
from dialnest_api.core.errors import ForbiddenError, UnauthorizedError
from dialnest_api.domain.rbac_catalogue import (
    ALL_PERMISSIONS,
    AccessScope,
    resolve_effective_permissions,
)
from dialnest_api.infrastructure.auth_jwt import JwtVerifier, VerifiedTokenClaims
from dialnest_api.infrastructure.models import (
    MembershipRole,
    Organization,
    OrganizationMembership,
    PlatformSupportGrant,
    Role,
    RolePermission,
    Team,
    User,
)
from dialnest_api.infrastructure.tenancy import TenantContext, apply_pg_tenant_context


@dataclass(frozen=True)
class AuthenticatedActor:
    user: User
    claims: VerifiedTokenClaims


def get_db(request: Request) -> Generator[Session]:
    factory: sessionmaker[Session] = request.app.state.db_session_factory
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def _extract_bearer_token(authorization: str | None) -> str:
    if not authorization:
        raise UnauthorizedError("Missing Authorization header.")
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise UnauthorizedError("Invalid Authorization header format.")
    return parts[1].strip()


def get_current_actor(
    request: Request,
    authorization: str | None = Header(default=None, alias="Authorization"),
    session: Session = Depends(get_db),
) -> AuthenticatedActor:
    """Verify JWT and resolve active User record."""
    settings: Settings = request.app.state.settings
    verifier = JwtVerifier(settings)
    token = _extract_bearer_token(authorization)
    claims = verifier.verify(token)

    user = session.scalar(select(User).where(User.auth_subject == claims.subject))
    if user is None:
        if not claims.email:
            raise UnauthorizedError("Authenticated user profile is incomplete.")
        user = User(
            auth_subject=claims.subject,
            email=claims.email,
            full_name=claims.full_name or claims.email.split("@")[0],
            is_platform_super_admin=False,
            is_active=True,
        )
        session.add(user)
        session.flush()

    if not user.is_active:
        raise UnauthorizedError("User account is deactivated.")

    return AuthenticatedActor(user=user, claims=claims)


def _compute_visible_hierarchy(
    session: Session,
    *,
    organization_id: uuid.UUID,
    membership: OrganizationMembership,
    scope: AccessScope,
) -> tuple[frozenset[uuid.UUID], frozenset[uuid.UUID]]:
    """Resolve visible team subtree and subordinate memberships for scope enforcement."""
    if scope == AccessScope.ORGANIZATION:
        all_team_ids = session.scalars(
            select(Team.id).where(Team.organization_id == organization_id)
        ).all()
        all_member_ids = session.scalars(
            select(OrganizationMembership.id).where(
                OrganizationMembership.organization_id == organization_id
            )
        ).all()
        return frozenset(all_team_ids), frozenset(all_member_ids)

    if scope in {AccessScope.SELF, AccessScope.ASSIGNED}:
        teams = frozenset({membership.team_id}) if membership.team_id else frozenset()
        return teams, frozenset({membership.id})

    # TEAM or HIERARCHY scope
    all_org_teams = list(
        session.scalars(select(Team).where(Team.organization_id == organization_id)).all()
    )
    children_by_parent: dict[uuid.UUID | None, list[uuid.UUID]] = {}
    for team in all_org_teams:
        children_by_parent.setdefault(team.parent_team_id, []).append(team.id)

    visible_teams: set[uuid.UUID] = set()
    if membership.team_id:
        visible_teams.add(membership.team_id)
        if scope == AccessScope.HIERARCHY:
            queue = [membership.team_id]
            while queue:
                curr = queue.pop(0)
                for child_id in children_by_parent.get(curr, []):
                    if child_id not in visible_teams:
                        visible_teams.add(child_id)
                        queue.append(child_id)

    # Also include direct/indirect reporting line subordinates when HIERARCHY
    org_members: list[OrganizationMembership] = list(
        session.scalars(
            select(OrganizationMembership).where(
                OrganizationMembership.organization_id == organization_id
            )
        ).all()
    )
    visible_members: set[uuid.UUID] = {membership.id}
    if visible_teams:
        for m in org_members:
            if m.team_id in visible_teams:
                visible_members.add(m.id)

    if scope == AccessScope.HIERARCHY:
        reports_by_mgr: dict[uuid.UUID | None, list[uuid.UUID]] = {}
        for m in org_members:
            reports_by_mgr.setdefault(m.reports_to_membership_id, []).append(m.id)
        m_queue = [membership.id]
        while m_queue:
            mgr_id = m_queue.pop(0)
            for rep_id in reports_by_mgr.get(mgr_id, []):
                if rep_id not in visible_members:
                    visible_members.add(rep_id)
                    m_queue.append(rep_id)

    return frozenset(visible_teams), frozenset(visible_members)


def get_tenant_context(
    actor: AuthenticatedActor = Depends(get_current_actor),
    x_organization_id: str | None = Header(default=None, alias="X-Organization-Id"),
    x_support_grant_id: str | None = Header(default=None, alias="X-Support-Grant-Id"),
    session: Session = Depends(get_db),
) -> TenantContext:
    """Resolve and verify active organization membership (never trust raw client org ID)."""
    if not x_organization_id:
        raise ForbiddenError("Active organization context is required.")

    try:
        org_id = uuid.UUID(x_organization_id.strip())
    except ValueError as exc:
        raise ForbiddenError("Invalid organization identifier.") from exc

    org = session.scalar(select(Organization).where(Organization.id == org_id))
    if org is None or org.lifecycle_state != "active":
        # Do not disclose existence of suspended/non-existent tenant to outsiders.
        raise ForbiddenError("Access to the requested organization is denied.")

    if x_support_grant_id:
        if not actor.user.is_platform_super_admin:
            raise ForbiddenError("Support grant access requires Super Admin privilege.")
        try:
            grant_uuid = uuid.UUID(x_support_grant_id.strip())
        except ValueError as exc:
            raise ForbiddenError("Invalid support grant identifier.") from exc

        now = datetime.now(UTC)
        grant = session.scalar(
            select(PlatformSupportGrant).where(
                PlatformSupportGrant.id == grant_uuid,
                PlatformSupportGrant.organization_id == org_id,
                PlatformSupportGrant.super_admin_user_id == actor.user.id,
            )
        )
        expires_at = grant.expires_at if grant else None
        if expires_at and expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)

        if grant is None or grant.revoked_at is not None or (expires_at and expires_at <= now):
            raise ForbiddenError("Support grant is invalid, revoked, or expired.")

        apply_pg_tenant_context(session, org_id)
        record_audit_event(
            session,
            organization_id=org_id,
            actor_user_id=actor.user.id,
            actor_type="super_admin",
            action="platform.support_access_used",
            resource_type="platform_support_grant",
            resource_id=str(grant.id),
            metadata={"reason_code": grant.reason_code, "scope": grant.scope},
        )
        granted_perms = (
            frozenset(p for p in ALL_PERMISSIONS if p.endswith(":read"))
            if grant.scope == "metadata_only"
            else ALL_PERMISSIONS
        )
        return TenantContext(
            organization_id=org_id,
            user_id=actor.user.id,
            membership_id=None,
            effective_permissions=granted_perms,
            effective_scope=AccessScope.ORGANIZATION,
            team_id=None,
            visible_team_ids=frozenset(),
            visible_membership_ids=frozenset(),
            is_support_grant=True,
            support_grant_id=grant.id,
        )

    membership = session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == org_id,
            OrganizationMembership.user_id == actor.user.id,
        )
    )
    if membership is None or membership.status != "active":
        raise ForbiddenError("Access to the requested organization is denied.")

    # Session/token revocation check on membership suspension or role update (AUTH-008)
    valid_after = membership.token_valid_after
    if valid_after is not None:
        if valid_after.tzinfo is None:
            valid_after = valid_after.replace(tzinfo=UTC)
        valid_after = valid_after.replace(microsecond=0)
        if actor.claims.issued_at is not None:
            issued_at = actor.claims.issued_at
            if issued_at.tzinfo is None:
                issued_at = issued_at.replace(tzinfo=UTC)
            if issued_at < valid_after:
                raise UnauthorizedError(
                    "Session has been invalidated due to membership or permission changes."
                )

    role_rows = list(
        session.scalars(
            select(Role)
            .join(MembershipRole, MembershipRole.role_id == Role.id)
            .where(
                MembershipRole.membership_id == membership.id,
                Role.organization_id == org_id,
            )
        ).all()
    )
    role_grants: list[tuple[AccessScope, list[tuple[str, str]]]] = []
    for role in role_rows:
        perms = list(
            session.scalars(select(RolePermission).where(RolePermission.role_id == role.id)).all()
        )
        role_grants.append(
            (
                AccessScope(role.default_scope),
                [(p.permission_key, p.effect) for p in perms],
            )
        )

    effective_perms, effective_scope = resolve_effective_permissions(role_grants)
    visible_teams, visible_members = _compute_visible_hierarchy(
        session,
        organization_id=org_id,
        membership=membership,
        scope=effective_scope,
    )
    apply_pg_tenant_context(session, org_id)

    return TenantContext(
        organization_id=org_id,
        user_id=actor.user.id,
        membership_id=membership.id,
        effective_permissions=effective_perms,
        effective_scope=effective_scope,
        team_id=membership.team_id,
        visible_team_ids=visible_teams,
        visible_membership_ids=visible_members,
    )


def require_permission(permission_key: str) -> Callable[[TenantContext], TenantContext]:
    """Dependency factory verifying a specific RBAC permission within the active tenant."""

    def _checker(ctx: TenantContext = Depends(get_tenant_context)) -> TenantContext:
        if permission_key not in ctx.effective_permissions:
            raise ForbiddenError(f"Missing required permission: {permission_key}")
        return ctx

    return _checker


def require_super_admin(
    actor: AuthenticatedActor = Depends(get_current_actor),
) -> AuthenticatedActor:
    """Restrict platform-admin routes strictly to DialNest internal Super Admins."""
    if not actor.user.is_platform_super_admin:
        raise ForbiddenError("Platform Super Admin privileges are required.")
    return actor
