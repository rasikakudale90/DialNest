"""Bulk CSV employee onboarding routes (preview + confirm)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.application.onboarding_import_service import (
    commit_employee_csv_import,
    preview_employee_csv_import,
)
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.rate_limiter import rate_limit
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(prefix="/onboarding", tags=["Onboarding"])


class CsvImportRequest(BaseModel):
    csv_text: str = Field(min_length=5, max_length=2_000_000)


@router.post("/employees/import-preview")
def post_import_preview(
    body: CsvImportRequest,
    ctx: TenantContext = Depends(require_permission(Permission.MEMBER_INVITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = preview_employee_csv_import(session, ctx=ctx, csv_text=body.csv_text)
    return {
        "total_rows": len(rows),
        "valid_count": sum(1 for r in rows if r.valid),
        "error_count": sum(1 for r in rows if not r.valid),
        "rows": [
            {
                "row_number": r.row_number,
                "email": r.email,
                "full_name": r.full_name,
                "role_slug": r.role_slug,
                "team_name": r.team_name,
                "valid": r.valid,
                "errors": r.errors,
            }
            for r in rows
        ],
    }


@router.post(
    "/employees/import-commit",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("bulk_import", limit_attr="RATE_LIMIT_SENSITIVE_PER_MINUTE"))],
)
def post_import_commit(
    body: CsvImportRequest,
    ctx: TenantContext = Depends(require_permission(Permission.MEMBER_INVITE.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    return commit_employee_csv_import(session, ctx=ctx, csv_text=body.csv_text)
