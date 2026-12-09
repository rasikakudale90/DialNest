"""RBAC roles and permission catalogue routes."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.application.organizations_service import (
    assign_roles_to_membership,
    create_custom_role,
)
from dialnest_api.domain.rbac_catalogue import (
    ALL_PERMISSIONS,
    SENSITIVE_PERMISSIONS,
    AccessScope,
    Permission,
)
from dialnest_api.infrastructure.models import Role, RolePermission
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(tags=["RBAC"])


class PermissionCatalogueItem(BaseModel):
    key: str
    sensitive: bool


class RoleResponse(BaseModel):
    id: uuid.UUID
    organization_id: uuid.UUID
    name: str
    slug: str
    is_system: bool
    default_scope: str
    permissions: list[str]


class CreateRoleRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9-_]+$")
    default_scope: AccessScope = AccessScope.ASSIGNED
    permissions: list[str] = Field(min_length=1)


class AssignMembershipRolesRequest(BaseModel):
    role_ids: list[uuid.UUID] = Field(min_length=1)


@router.get("/roles/permissions", response_model=list[PermissionCatalogueItem])
def get_permission_catalogue(
    _: TenantContext = Depends(require_permission(Permission.ROLE_READ.value)),
) -> list[PermissionCatalogueItem]:
    return [
        PermissionCatalogueItem(key=key, sensitive=key in SENSITIVE_PERMISSIONS)
        for key in sorted(ALL_PERMISSIONS)
    ]


@router.get("/roles", response_model=list[RoleResponse])
def list_roles(
    ctx: TenantContext = Depends(require_permission(Permission.ROLE_READ.value)),
    session: Session = Depends(get_db),
) -> list[RoleResponse]:
    roles = list(
        session.scalars(
            select(Role).where(Role.organization_id == ctx.organization_id).order_by(Role.name)
        ).all()
    )
    results: list[RoleResponse] = []
    for role in roles:
        perms = list(
            session.scalars(
                select(RolePermission.permission_key).where(
                    RolePermission.role_id == role.id,
                    RolePermission.effect == "allow",
                )
            ).all()
        )
        results.append(
            RoleResponse(
                id=role.id,
                organization_id=role.organization_id,
                name=role.name,
                slug=role.slug,
                is_system=role.is_system,
                default_scope=role.default_scope,
                permissions=sorted(perms),
            )
        )
    return results


@router.post("/roles", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
def post_custom_role(
    body: CreateRoleRequest,
    ctx: TenantContext = Depends(require_permission(Permission.ROLE_MANAGE.value)),
    session: Session = Depends(get_db),
) -> RoleResponse:
    role = create_custom_role(
        session,
        ctx=ctx,
        name=body.name,
        slug=body.slug,
        default_scope=body.default_scope,
        permissions=body.permissions,
    )
    return RoleResponse(
        id=role.id,
        organization_id=role.organization_id,
        name=role.name,
        slug=role.slug,
        is_system=role.is_system,
        default_scope=role.default_scope,
        permissions=sorted(set(body.permissions)),
    )


@router.put("/memberships/{membership_id}/roles", status_code=status.HTTP_200_OK)
def put_membership_roles(
    membership_id: uuid.UUID,
    body: AssignMembershipRolesRequest,
    ctx: TenantContext = Depends(require_permission(Permission.ROLE_MANAGE.value)),
    session: Session = Depends(get_db),
) -> dict[str, str]:
    assign_roles_to_membership(
        session,
        ctx=ctx,
        membership_id=membership_id,
        role_ids=body.role_ids,
    )
    return {"status": "updated"}
