"""Liveness and dependency readiness endpoints."""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from dialnest_api.core.config import Settings
from dialnest_api.infrastructure.db import check_database_health
from dialnest_api.infrastructure.redis_client import check_redis_health

router = APIRouter(prefix="/health", tags=["Health"])


class LivenessResponse(BaseModel):
    status: Literal["ok"]
    service: str
    environment: str


class DependencyStatus(BaseModel):
    database: Literal["ok", "unavailable"]
    redis: Literal["ok", "unavailable"]


class ReadinessResponse(BaseModel):
    status: Literal["ready", "degraded"]
    dependencies: DependencyStatus


def _get_db_probe(request: Request) -> Callable[[], bool]:
    override: Callable[[], bool] | None = getattr(request.app.state, "db_health_probe", None)
    if override is not None:
        return override
    engine = request.app.state.db_engine
    return lambda: check_database_health(engine)


def _get_redis_probe(request: Request) -> Callable[[], bool]:
    override: Callable[[], bool] | None = getattr(request.app.state, "redis_health_probe", None)
    if override is not None:
        return override
    settings: Settings = request.app.state.settings
    return lambda: check_redis_health(settings)


@router.get("/live", response_model=LivenessResponse)
def health_live(request: Request) -> LivenessResponse:
    """Confirm the API process is alive without touching external dependencies."""
    settings: Settings = request.app.state.settings
    return LivenessResponse(
        status="ok",
        service="dialnest-api",
        environment=settings.APP_ENV,
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ReadinessResponse}},
)
def health_ready(request: Request) -> JSONResponse:
    """Verify PostgreSQL and Redis dependency connectivity."""
    db_ok = _get_db_probe(request)()
    redis_ok = _get_redis_probe(request)()
    all_ok = db_ok and redis_ok

    payload = ReadinessResponse(
        status="ready" if all_ok else "degraded",
        dependencies=DependencyStatus(
            database="ok" if db_ok else "unavailable",
            redis="ok" if redis_ok else "unavailable",
        ),
    )
    return JSONResponse(
        status_code=status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
        content=payload.model_dump(),
    )
