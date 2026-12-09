# DialNest System Overview

**Service Boundary:** Modular monolith API (`services/api`) + separate Celery worker (`services/worker`) backed by PostgreSQL, Redis, Private Object Storage, Google Gemini, and Brevo Email.

## Component Boundaries

1. **Transport (`dialnest_api/transport/`):** FastAPI routers, Pydantic schemas, ASGI request-ID & security-header middleware, standardized error envelopes.
2. **Application (`dialnest_api/application/`):** Auth/tenant context resolution (`auth_dependencies.py`), RBAC & organizations (`organizations_service.py`), CRM (`crm_service.py`), CSV onboarding (`onboarding_import_service.py`), Recordings (`recording_service.py`), AI pipeline & approval queue (`ai_service.py`), Analytics (`analytics_service.py`), Notifications/SSE (`notifications_service.py`), Operations (`operations_service.py`), Governance (`governance_service.py`), Audit (`audit_service.py`).
3. **Domain (`dialnest_api/domain/`):** RBAC catalogue & scope ceiling validation, India phone normalization, recording magic-byte validation & state machine.
4. **Infrastructure (`dialnest_api/infrastructure/`):** SQLAlchemy ORM models + RLS context (`tenancy.py`), JWT verifier (`auth_jwt.py`), Private Storage (`storage.py`), Gemini AI (`ai_provider.py`), Brevo Email (`email_provider.py`).
5. **Worker (`services/worker`):** Celery tasks importing shared services directly (`ai_tasks.py`).
