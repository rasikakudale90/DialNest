"""Role-scoped analytics and audited export routes."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from dialnest_api.application.analytics_service import (
    export_scoped_calls_csv,
    get_scoped_analytics_summary,
)
from dialnest_api.application.auth_dependencies import get_db, require_permission
from dialnest_api.domain.rbac_catalogue import Permission
from dialnest_api.infrastructure.rate_limiter import rate_limit
from dialnest_api.infrastructure.tenancy import TenantContext

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary")
def get_analytics_summary(
    from_dt: datetime | None = Query(default=None, alias="from"),
    to_dt: datetime | None = Query(default=None, alias="to"),
    ctx: TenantContext = Depends(require_permission(Permission.ANALYTICS_READ.value)),
    session: Session = Depends(get_db),
) -> dict[str, Any]:
    return get_scoped_analytics_summary(session, ctx=ctx, from_dt=from_dt, to_dt=to_dt)


@router.get(
    "/export",
    dependencies=[
        Depends(rate_limit("analytics_export", limit_attr="RATE_LIMIT_SENSITIVE_PER_MINUTE"))
    ],
)
def export_analytics_csv(
    ctx: TenantContext = Depends(require_permission(Permission.ANALYTICS_EXPORT.value)),
    session: Session = Depends(get_db),
) -> Response:
    csv_text = export_scoped_calls_csv(session, ctx=ctx)
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="dialnest-calls-export.csv"'},
    )
