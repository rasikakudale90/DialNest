"""Top-level /api/v1 router registry."""

from __future__ import annotations

from fastapi import APIRouter

from dialnest_api.transport.v1.ai import router as ai_router
from dialnest_api.transport.v1.analytics import router as analytics_router
from dialnest_api.transport.v1.audit import router as audit_router
from dialnest_api.transport.v1.auth import router as auth_router
from dialnest_api.transport.v1.crm import router as crm_router
from dialnest_api.transport.v1.governance import router as governance_router
from dialnest_api.transport.v1.health import router as health_router
from dialnest_api.transport.v1.hierarchy import router as hierarchy_router
from dialnest_api.transport.v1.notifications import router as notifications_router
from dialnest_api.transport.v1.onboarding import router as onboarding_router
from dialnest_api.transport.v1.operations import router as operations_router
from dialnest_api.transport.v1.organizations import router as organizations_router
from dialnest_api.transport.v1.platform_admin import router as platform_admin_router
from dialnest_api.transport.v1.rbac import router as rbac_router
from dialnest_api.transport.v1.recordings import router as recordings_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(organizations_router)
api_v1_router.include_router(hierarchy_router)
api_v1_router.include_router(rbac_router)
api_v1_router.include_router(crm_router)
api_v1_router.include_router(onboarding_router)
api_v1_router.include_router(recordings_router)
api_v1_router.include_router(ai_router)
api_v1_router.include_router(analytics_router)
api_v1_router.include_router(notifications_router)
api_v1_router.include_router(operations_router)
api_v1_router.include_router(governance_router)
api_v1_router.include_router(audit_router)
api_v1_router.include_router(platform_admin_router)
