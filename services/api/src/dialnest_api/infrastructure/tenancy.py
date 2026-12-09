"""Tenant context model and PostgreSQL RLS session scoping."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.orm import Session

from dialnest_api.domain.rbac_catalogue import AccessScope


@dataclass(frozen=True)
class TenantContext:
    """Verified server-side tenant & authorization context for a single request or job."""

    organization_id: uuid.UUID
    user_id: uuid.UUID
    membership_id: uuid.UUID | None
    effective_permissions: frozenset[str]
    effective_scope: AccessScope
    team_id: uuid.UUID | None
    visible_team_ids: frozenset[uuid.UUID]
    visible_membership_ids: frozenset[uuid.UUID]
    is_support_grant: bool = False
    support_grant_id: uuid.UUID | None = None


def apply_pg_tenant_context(session: Session, organization_id: uuid.UUID) -> None:
    """Bind PostgreSQL transaction-local GUC for Row-Level Security (safe with connection pools)."""
    bind = session.get_bind()
    if bind.dialect.name == "postgresql":
        session.execute(
            text("SELECT set_config('app.current_organization_id', :org_id, true)"),
            {"org_id": str(organization_id)},
        )
