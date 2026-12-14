"""Authenticated actor & resolved organization context endpoints."""

from __future__ import annotations

import time
import uuid
from typing import Any

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import (
    AuthenticatedActor,
    get_current_actor,
    get_db,
    get_tenant_context,
)
from dialnest_api.application.organizations_service import list_user_organizations
from dialnest_api.core.config import Settings, get_settings
from dialnest_api.infrastructure.models import User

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


class DevTokenRequest(BaseModel):
    email: str = Field(min_length=4, max_length=320)


@router.post("/dev-token")
def issue_local_dev_token(
    payload: DevTokenRequest,
    session: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    """Issue a short-lived HS256 JWT for local development only."""
    if settings.APP_ENV != "local" or not settings.AUTH_ALLOW_LOCAL_HS256:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")

    email = payload.email.strip().lower()
    user = session.scalar(select(User).where(User.email == email))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No active local user found for that email.",
        )

    now = int(time.time())
    token = jwt.encode(
        {
            "sub": user.auth_subject,
            "email": user.email,
            "iss": settings.AUTH_ISSUER_URL,
            "aud": settings.AUTH_JWT_AUDIENCE,
            "iat": now,
            "exp": now + 86400,
        },
        settings.AUTH_JWT_SECRET,
        algorithm="HS256",
    )
    return {"access_token": token, "token_type": "bearer"}
