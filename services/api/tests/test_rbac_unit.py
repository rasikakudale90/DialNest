"""Unit tests for RBAC permission resolution and privilege-escalation ceiling checks."""

from __future__ import annotations

from dialnest_api.domain.rbac_catalogue import (
    AccessScope,
    Permission,
    resolve_effective_permissions,
    validate_custom_role_ceiling,
)


def test_effective_permissions_union_and_explicit_deny() -> None:
    perms, scope = resolve_effective_permissions(
        [
            (
                AccessScope.ASSIGNED,
                [
                    (Permission.CRM_READ.value, "allow"),
                    (Permission.CRM_EXPORT.value, "allow"),
                ],
            ),
            (
                AccessScope.TEAM,
                [
                    (Permission.ANALYTICS_READ.value, "allow"),
                    (Permission.CRM_EXPORT.value, "deny"),
                ],
            ),
        ]
    )
    assert scope == AccessScope.TEAM
    assert Permission.CRM_READ.value in perms
    assert Permission.ANALYTICS_READ.value in perms
    assert Permission.CRM_EXPORT.value not in perms


def test_custom_role_ceiling_blocks_permission_and_scope_escalation() -> None:
    violations = validate_custom_role_ceiling(
        creator_permissions=frozenset({Permission.CRM_READ.value, Permission.ROLE_MANAGE.value}),
        creator_scope=AccessScope.TEAM,
        requested_permissions={Permission.CRM_READ.value, Permission.GOVERNANCE_AUDIT_READ.value},
        requested_scope=AccessScope.ORGANIZATION,
    )
    assert len(violations) == 2
    assert "governance:audit_read" in violations[0]
    assert "organization" in violations[1]


def test_custom_role_ceiling_allows_subset() -> None:
    violations = validate_custom_role_ceiling(
        creator_permissions=frozenset({Permission.CRM_READ.value, Permission.CRM_WRITE.value}),
        creator_scope=AccessScope.HIERARCHY,
        requested_permissions={Permission.CRM_READ.value},
        requested_scope=AccessScope.TEAM,
    )
    assert violations == []
