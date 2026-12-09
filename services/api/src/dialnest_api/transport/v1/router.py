"""Top-level /api/v1 router registry."""

from __future__ import annotations

from fastapi import APIRouter

from dialnest_api.transport.v1.health import router as health_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
