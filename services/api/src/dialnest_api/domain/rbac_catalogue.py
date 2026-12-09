"""Canonical RBAC permission catalogue, system roles, and scope ceiling rules."""

from __future__ import annotations

from enum import StrEnum


class AccessScope(StrEnum):
    """Record visibility scope ordered from narrowest to broadest."""

    SELF = "self"
    ASSIGNED = "assigned"
    TEAM = "team"
    HIERARCHY = "hierarchy"
    ORGANIZATION = "organization"


SCOPE_RANK: dict[AccessScope, int] = {
    AccessScope.SELF: 1,
    AccessScope.ASSIGNED: 2,
    AccessScope.TEAM: 3,
    AccessScope.HIERARCHY: 4,
    AccessScope.ORGANIZATION: 5,
}


class Permission(StrEnum):
    """Explicit permission catalogue across all DialNest backend domains."""

    ORG_READ = "org:read"
    ORG_UPDATE = "org:update"
    ORG_ONBOARDING = "org:onboarding"
    HIERARCHY_READ = "hierarchy:read"
    HIERARCHY_MANAGE = "hierarchy:manage"
    ROLE_READ = "role:read"
    ROLE_MANAGE = "role:manage"
    MEMBER_READ = "member:read"
    MEMBER_INVITE = "member:invite"
    MEMBER_MANAGE = "member:manage"
    CRM_READ = "crm:read"
    CRM_WRITE = "crm:write"
    CRM_DELETE = "crm:delete"
    CRM_EXPORT = "crm:export"
    RECORDING_READ = "recording:read"
    RECORDING_UPLOAD = "recording:upload"
    RECORDING_DELETE = "recording:delete"
    AI_READ = "ai:read"
    AI_REVIEW = "ai:review"
    AI_POLICY_MANAGE = "ai:policy_manage"
    ANALYTICS_READ = "analytics:read"
    ANALYTICS_EXPORT = "analytics:export"
    GOVERNANCE_AUDIT_READ = "governance:audit_read"
    GOVERNANCE_RETENTION_MANAGE = "governance:retention_manage"
    INTEGRATION_MANAGE = "integration:manage"


ALL_PERMISSIONS: frozenset[str] = frozenset(p.value for p in Permission)

SENSITIVE_PERMISSIONS: frozenset[str] = frozenset(
    {
        Permission.ROLE_MANAGE.value,
        Permission.CRM_EXPORT.value,
        Permission.RECORDING_READ.value,
        Permission.RECORDING_DELETE.value,
        Permission.AI_POLICY_MANAGE.value,
        Permission.ANALYTICS_EXPORT.value,
        Permission.GOVERNANCE_AUDIT_READ.value,
        Permission.GOVERNANCE_RETENTION_MANAGE.value,
        Permission.INTEGRATION_MANAGE.value,
    }
)


SYSTEM_ROLE_DEFINITIONS: dict[str, tuple[str, AccessScope, frozenset[str]]] = {
    "owner": (
        "Organization Owner",
        AccessScope.ORGANIZATION,
        ALL_PERMISSIONS,
    ),
    "admin": (
        "Organization Admin",
        AccessScope.ORGANIZATION,
        ALL_PERMISSIONS - {Permission.GOVERNANCE_RETENTION_MANAGE.value},
    ),
    "manager": (
        "Manager",
        AccessScope.HIERARCHY,
        frozenset(
            {
                Permission.ORG_READ.value,
                Permission.HIERARCHY_READ.value,
                Permission.MEMBER_READ.value,
                Permission.CRM_READ.value,
                Permission.CRM_WRITE.value,
                Permission.RECORDING_READ.value,
                Permission.RECORDING_UPLOAD.value,
                Permission.AI_READ.value,
                Permission.AI_REVIEW.value,
                Permission.ANALYTICS_READ.value,
            }
        ),
    ),
    "supervisor": (
        "Supervisor",
        AccessScope.TEAM,
        frozenset(
            {
                Permission.ORG_READ.value,
                Permission.HIERARCHY_READ.value,
                Permission.MEMBER_READ.value,
                Permission.CRM_READ.value,
                Permission.CRM_WRITE.value,
                Permission.RECORDING_READ.value,
                Permission.AI_READ.value,
                Permission.AI_REVIEW.value,
                Permission.ANALYTICS_READ.value,
            }
        ),
    ),
    "employee": (
        "Sales Employee",
        AccessScope.ASSIGNED,
        frozenset(
            {
                Permission.ORG_READ.value,
                Permission.CRM_READ.value,
                Permission.CRM_WRITE.value,
                Permission.RECORDING_READ.value,
                Permission.RECORDING_UPLOAD.value,
                Permission.AI_READ.value,
                Permission.AI_REVIEW.value,
            }
        ),
    ),
    "analyst": (
        "Analyst",
        AccessScope.ORGANIZATION,
        frozenset(
            {
                Permission.ORG_READ.value,
                Permission.HIERARCHY_READ.value,
                Permission.CRM_READ.value,
                Permission.AI_READ.value,
                Permission.ANALYTICS_READ.value,
            }
        ),
    ),
}


def validate_custom_role_ceiling(
    *,
    creator_permissions: frozenset[str],
    creator_scope: AccessScope,
    requested_permissions: set[str],
    requested_scope: AccessScope,
) -> list[str]:
    """Ensure a custom-role admin cannot grant permissions or scope above their own ceiling."""
    violations: list[str] = []
    unknown = requested_permissions - ALL_PERMISSIONS
    if unknown:
        violations.append(f"Unknown permissions: {', '.join(sorted(unknown))}")

    escalated_perms = (requested_permissions & ALL_PERMISSIONS) - creator_permissions
    if escalated_perms:
        violations.append(
            f"Cannot grant permissions outside actor ceiling: {', '.join(sorted(escalated_perms))}"
        )

    if SCOPE_RANK[requested_scope] > SCOPE_RANK[creator_scope]:
        violations.append(
            f"Cannot grant scope '{requested_scope.value}' above "
            f"actor scope '{creator_scope.value}'."
        )
    return violations


def resolve_effective_permissions(
    role_grants: list[tuple[AccessScope, list[tuple[str, str]]]],
) -> tuple[frozenset[str], AccessScope]:
    """Compute effective permissions (allow union minus explicit deny) and widest granted scope."""
    allowed: set[str] = set()
    denied: set[str] = set()
    widest_scope = AccessScope.SELF

    for scope, perms in role_grants:
        if SCOPE_RANK[scope] > SCOPE_RANK[widest_scope]:
            widest_scope = scope
        for perm_key, effect in perms:
            if effect == "deny":
                denied.add(perm_key)
            elif effect == "allow":
                allowed.add(perm_key)

    return frozenset(allowed - denied), widest_scope
