"""Cross-tenant isolation, RBAC enforcement, invitation, and Super Admin tests (Phase 2)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from conftest import issue_test_jwt
from dialnest_api.domain.rbac_catalogue import AccessScope, Permission
from dialnest_api.infrastructure.models import Organization, Role, RolePermission, User
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker


def _auth_headers(token: str, org_id: str | None = None) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {token}"}
    if org_id is not None:
        headers["X-Organization-Id"] = org_id
    return headers


def test_missing_or_invalid_tenant_context_denied(client: TestClient) -> None:
    token = issue_test_jwt(sub="sub-user-1", email="owner1@example.com")
    # Missing X-Organization-Id must fail closed (TEN-011)
    resp_missing = client.get("/api/v1/organizations/current", headers=_auth_headers(token))
    assert resp_missing.status_code == 403

    # Non-existent org UUID must deny without leaking existence
    resp_unknown = client.get(
        "/api/v1/organizations/current",
        headers=_auth_headers(token, str(uuid.uuid4())),
    )
    assert resp_unknown.status_code == 403


def test_tampered_jwt_rejected(client: TestClient) -> None:
    bad_token = issue_test_jwt(
        sub="sub-attacker",
        email="attacker@example.com",
        secret="wrong-secret-key-at-least-32-characters-long",
    )
    resp = client.get("/api/v1/organizations/mine", headers=_auth_headers(bad_token))
    assert resp.status_code == 401


def test_cross_tenant_isolation_and_hierarchy_boundaries(client: TestClient) -> None:
    owner_a_token = issue_test_jwt(
        sub="sub-owner-a", email="ownera@example.com", full_name="Owner A"
    )
    owner_b_token = issue_test_jwt(
        sub="sub-owner-b", email="ownerb@example.com", full_name="Owner B"
    )

    org_a = client.post(
        "/api/v1/organizations",
        json={"name": "Alpha Realty", "slug": "alpha-realty"},
        headers=_auth_headers(owner_a_token),
    )
    assert org_a.status_code == 201
    org_a_id = org_a.json()["id"]

    org_b = client.post(
        "/api/v1/organizations",
        json={"name": "Beta EdTech", "slug": "beta-edtech"},
        headers=_auth_headers(owner_b_token),
    )
    assert org_b.status_code == 201
    org_b_id = org_b.json()["id"]

    # Owner A creates a team in Org A
    team_a = client.post(
        "/api/v1/teams",
        json={"name": "Pune North", "unit_type": "branch"},
        headers=_auth_headers(owner_a_token, org_a_id),
    )
    assert team_a.status_code == 201
    team_a_id = team_a.json()["id"]

    # Owner B CANNOT access Org A settings, teams, roles, or audit events
    assert (
        client.get(
            "/api/v1/organizations/current", headers=_auth_headers(owner_b_token, org_a_id)
        ).status_code
        == 403
    )
    assert (
        client.get("/api/v1/teams", headers=_auth_headers(owner_b_token, org_a_id)).status_code
        == 403
    )
    assert (
        client.get(
            "/api/v1/audit-events", headers=_auth_headers(owner_b_token, org_a_id)
        ).status_code
        == 403
    )

    # Owner B CANNOT link an Org B team to a parent_team_id belonging to Org A
    cross_parent = client.post(
        "/api/v1/teams",
        json={"name": "Fake Child", "unit_type": "team", "parent_team_id": team_a_id},
        headers=_auth_headers(owner_b_token, org_b_id),
    )
    assert cross_parent.status_code == 404


def test_invitation_acceptance_suspension_and_session_invalidation(client: TestClient) -> None:
    owner_token = issue_test_jwt(sub="sub-inv-owner", email="invowner@example.com")
    rep_token_old = issue_test_jwt(
        sub="sub-inv-rep",
        email="rep@example.com",
        issued_at=datetime.now(UTC) - timedelta(minutes=5),
    )
    outsider_token = issue_test_jwt(sub="sub-outsider", email="outsider@example.com")

    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Gamma Finance", "slug": "gamma-finance"},
        headers=_auth_headers(owner_token),
    ).json()["id"]

    roles = client.get("/api/v1/roles", headers=_auth_headers(owner_token, org_id)).json()
    employee_role = next(r for r in roles if r["slug"] == "employee")

    invite_resp = client.post(
        "/api/v1/invitations",
        json={"email": "rep@example.com", "role_id": employee_role["id"]},
        headers=_auth_headers(owner_token, org_id),
    )
    assert invite_resp.status_code == 201
    invite_token = invite_resp.json()["invite_token"]

    # Wrong user cannot accept another person's invitation (US-002 AC2)
    wrong_accept = client.post(
        "/api/v1/invitations/accept",
        json={"token": invite_token},
        headers=_auth_headers(outsider_token),
    )
    assert wrong_accept.status_code == 403

    # Intended user accepts invitation
    rep_accept = client.post(
        "/api/v1/invitations/accept",
        json={"token": invite_token},
        headers=_auth_headers(rep_token_old),
    )
    assert rep_accept.status_code == 200
    membership_id = rep_accept.json()["id"]

    # Rep can read org info, but CANNOT perform admin/RBAC/audit actions
    assert (
        client.get(
            "/api/v1/organizations/current", headers=_auth_headers(rep_token_old, org_id)
        ).status_code
        == 200
    )
    assert (
        client.patch(
            "/api/v1/organizations/current",
            json={"name": "Hijacked"},
            headers=_auth_headers(rep_token_old, org_id),
        ).status_code
        == 403
    )
    assert (
        client.get("/api/v1/audit-events", headers=_auth_headers(rep_token_old, org_id)).status_code
        == 403
    )

    # Suspending rep immediately denies access (ORG-007)
    suspend_resp = client.patch(
        f"/api/v1/memberships/{membership_id}",
        json={"status": "suspended"},
        headers=_auth_headers(owner_token, org_id),
    )
    assert suspend_resp.status_code == 200
    assert (
        client.get(
            "/api/v1/organizations/current", headers=_auth_headers(rep_token_old, org_id)
        ).status_code
        == 403
    )

    # Reactivating rep still rejects rep_token_old issued before suspension (AUTH-008)
    client.patch(
        f"/api/v1/memberships/{membership_id}",
        json={"status": "active"},
        headers=_auth_headers(owner_token, org_id),
    )
    assert (
        client.get(
            "/api/v1/organizations/current", headers=_auth_headers(rep_token_old, org_id)
        ).status_code
        == 401
    )

    # Fresh token issued after reactivation succeeds
    rep_token_fresh = issue_test_jwt(
        sub="sub-inv-rep",
        email="rep@example.com",
        issued_at=datetime.now(UTC),
    )
    assert (
        client.get(
            "/api/v1/organizations/current", headers=_auth_headers(rep_token_fresh, org_id)
        ).status_code
        == 200
    )


def test_custom_role_escalation_blocked_end_to_end(client: TestClient, api_app: FastAPI) -> None:
    owner_token = issue_test_jwt(sub="sub-esc-owner", email="escowner@example.com")
    subadmin_token = issue_test_jwt(sub="sub-esc-admin", email="subadmin@example.com")

    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Delta Auto", "slug": "delta-auto"},
        headers=_auth_headers(owner_token),
    ).json()["id"]

    # Owner creates a delegated role-admin with TEAM scope and NO retention permission
    delegated_role = client.post(
        "/api/v1/roles",
        json={
            "name": "Branch Role Admin",
            "slug": "branch-role-admin",
            "default_scope": AccessScope.TEAM.value,
            "permissions": [
                Permission.ORG_READ.value,
                Permission.ROLE_READ.value,
                Permission.ROLE_MANAGE.value,
                Permission.CRM_READ.value,
            ],
        },
        headers=_auth_headers(owner_token, org_id),
    )
    assert delegated_role.status_code == 201
    delegated_role_id = delegated_role.json()["id"]

    inv_token = client.post(
        "/api/v1/invitations",
        json={"email": "subadmin@example.com", "role_id": delegated_role_id},
        headers=_auth_headers(owner_token, org_id),
    ).json()["invite_token"]
    client.post(
        "/api/v1/invitations/accept",
        json={"token": inv_token},
        headers=_auth_headers(subadmin_token),
    )

    # Delegated role-admin tries to create a role with governance:retention_manage -> 403
    escalate_perm = client.post(
        "/api/v1/roles",
        json={
            "name": "Super Role",
            "slug": "super-role",
            "default_scope": AccessScope.TEAM.value,
            "permissions": [
                Permission.CRM_READ.value,
                Permission.GOVERNANCE_RETENTION_MANAGE.value,
            ],
        },
        headers=_auth_headers(subadmin_token, org_id),
    )
    assert escalate_perm.status_code == 403

    # Delegated role-admin tries to create a role with ORGANIZATION scope -> 403
    escalate_scope = client.post(
        "/api/v1/roles",
        json={
            "name": "Wide Role",
            "slug": "wide-role",
            "default_scope": AccessScope.ORGANIZATION.value,
            "permissions": [Permission.CRM_READ.value],
        },
        headers=_auth_headers(subadmin_token, org_id),
    )
    assert escalate_scope.status_code == 403

    # Verify audit trail recorded organization & role creation inside this tenant
    audit_resp = client.get("/api/v1/audit-events", headers=_auth_headers(owner_token, org_id))
    assert audit_resp.status_code == 200
    actions = {item["action"] for item in audit_resp.json()["items"]}
    assert "organization.created" in actions
    assert "rbac.role_created" in actions

    # Ensure role count didn't grow from rejected attempts
    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        role_slugs = list(
            s.scalars(select(Role.slug).where(Role.organization_id == uuid.UUID(org_id))).all()
        )
        assert "super-role" not in role_slugs
        assert "wide-role" not in role_slugs
        assert len(list(s.scalars(select(RolePermission)).all())) > 0


def test_platform_super_admin_isolation_and_audited_support_grant(
    client: TestClient, api_app: FastAPI
) -> None:
    owner_token = issue_test_jwt(sub="sub-plat-owner", email="platowner@example.com")
    super_token = issue_test_jwt(sub="sub-super-admin", email="superadmin@dialnest.internal")

    org_id = client.post(
        "/api/v1/organizations",
        json={"name": "Epsilon Insurance", "slug": "epsilon-ins"},
        headers=_auth_headers(owner_token),
    ).json()["id"]

    # Ensure super admin user exists and mark is_platform_super_admin=True in DB
    client.get("/api/v1/organizations/mine", headers=_auth_headers(super_token))
    factory: sessionmaker[Session] = api_app.state.db_session_factory
    with factory() as s:
        sa_user = s.scalar(select(User).where(User.auth_subject == "sub-super-admin"))
        assert sa_user is not None
        sa_user.is_platform_super_admin = True
        s.commit()

    # Tenant owner CANNOT access platform super-admin endpoints
    assert (
        client.get("/api/v1/platform/organizations", headers=_auth_headers(owner_token)).status_code
        == 403
    )

    # Super Admin CANNOT access tenant data without an explicit support grant
    assert (
        client.get(
            "/api/v1/organizations/current", headers=_auth_headers(super_token, org_id)
        ).status_code
        == 403
    )

    # Create a time-limited, reason-coded support grant
    grant_resp = client.post(
        "/api/v1/platform/support-grants",
        json={
            "organization_id": org_id,
            "reason_code": "TICKET_DEBUG",
            "reason_detail": "Customer reported workspace settings issue on ticket #402",
            "scope": "metadata_only",
            "duration_minutes": 30,
        },
        headers=_auth_headers(super_token),
    )
    assert grant_resp.status_code == 201
    grant_id = grant_resp.json()["id"]

    # With grant header, Super Admin can read scoped metadata and action is audited
    headers_with_grant = {**_auth_headers(super_token, org_id), "X-Support-Grant-Id": grant_id}
    assert (
        client.get("/api/v1/organizations/current", headers=headers_with_grant).status_code == 200
    )
    # metadata_only grant cannot mutate org settings
    assert (
        client.patch(
            "/api/v1/organizations/current",
            json={"name": "Mutated"},
            headers=headers_with_grant,
        ).status_code
        == 403
    )

    # Revoking grant blocks further access immediately
    revoke_resp = client.post(
        f"/api/v1/platform/support-grants/{grant_id}/revoke",
        headers=_auth_headers(super_token),
    )
    assert revoke_resp.status_code == 200
    assert (
        client.get("/api/v1/organizations/current", headers=headers_with_grant).status_code == 403
    )

    # Confirm tenant audit trail contains both grant creation, usage, and revocation
    audits = client.get("/api/v1/audit-events", headers=_auth_headers(owner_token, org_id)).json()[
        "items"
    ]
    audit_actions = {a["action"] for a in audits}
    assert "platform.support_grant_created" in audit_actions
    assert "platform.support_access_used" in audit_actions
    assert "platform.support_grant_revoked" in audit_actions

    # Confirm lifecycle suspension blocks tenant owner access immediately
    client.patch(
        f"/api/v1/platform/organizations/{org_id}/lifecycle",
        json={"lifecycle_state": "suspended"},
        headers=_auth_headers(super_token),
    )
    assert (
        client.get(
            "/api/v1/organizations/current", headers=_auth_headers(owner_token, org_id)
        ).status_code
        == 403
    )

    # Confirm org row still exists in DB for platform visibility
    with factory() as s:
        org_row = s.scalar(select(Organization).where(Organization.id == uuid.UUID(org_id)))
        assert org_row is not None
        assert org_row.lifecycle_state == "suspended"
