"""Authenticated actor & resolved organization context endpoints."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import (
    AuthenticatedActor,
    get_current_actor,
    get_db,
    get_tenant_context,
)
from dialnest_api.application.organizations_service import list_user_organizations

router = APIRouter(prefix="/auth", tags=["Identity & Session"])


@router.get("/me")
def get_me(
    actor: AuthenticatedActor = Depends(get_current_actor),
    x_organization_id: uuid.UUID | None = Header(default=None, alias="X-Organization-Id"),
    x_support_grant_id: str | None = Header(default=None, alias="X-Support-Grant-Id"),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    """Return verified identity, accessible organizations, and optional active RBAC scope."""
    orgs = list_user_organizations(session, user_id=actor.user.id)
    active_ctx: dict[str, Any] | None = None
    if x_organization_id is not None:
        ctx = get_tenant_context(
            actor=actor,
            x_organization_id=str(x_organization_id),
            x_support_grant_id=x_support_grant_id,
            session=session,
        )
        active_ctx = {
            "organization_id": str(ctx.organization_id),
            "membership_id": str(ctx.membership_id) if ctx.membership_id else None,
            "team_id": str(ctx.team_id) if ctx.team_id else None,
            "effective_scope": ctx.effective_scope.value,
            "effective_permissions": sorted(ctx.effective_permissions),
            "is_support_grant": ctx.is_support_grant,
        }

    return {
        "user": {
            "id": str(actor.user.id),
            "email": actor.user.email,
            "full_name": actor.user.full_name,
            "is_platform_super_admin": actor.user.is_platform_super_admin,
            "is_active": actor.user.is_active,
        },
        "organizations": [
            {
                "id": str(o.id),
                "name": o.name,
                "slug": o.slug,
                "lifecycle_state": o.lifecycle_state,
            }
            for o in orgs
        ],
        "active_context": active_ctx,
    }
