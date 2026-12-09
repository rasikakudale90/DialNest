# ADR-001: Backend Modular Monolith with Python + FastAPI

- **Status:** Accepted (aligned with PRD §20.1 & SRS §3.1)
- **Date:** 9 December 2026
- **Owner approval:** Confirmed in PRD §20.1; backend-first execution approved 9 Dec 2026
- **Requirement IDs:** `API-001..010`, `FR-OPS-001..002`, `SRS §3.1`, `SRS §7`

## Context
DialNest requires a multi-tenant backend serving both a future Next.js web workspace and an Android employee app, plus long-running audio/AI processing, strict RBAC, OpenAPI contracts, and ₹0 initial hosting feasibility.

## Decision drivers
- Maintain clear domain boundaries (`identity`, `organizations`, `rbac`, `tenancy`, `crm`, `recordings`, `ai_intelligence`, `analytics`, `notifications`, `governance`, `operations`) without premature microservice complexity.
- Separate synchronous API request handling (`services/api`) from asynchronous media/AI execution (`services/worker`) while sharing one domain/persistence layer.
- Publish typed OpenAPI v3 contracts for future Web and Android clients.
- Python 3.13+ ecosystem provides mature async HTTP, validation, SQLAlchemy, Alembic, Celery, and Google Gemini SDK support.

## Options considered
1. **Python + FastAPI modular monolith + Celery worker** (Selected)
2. Node.js/TypeScript (NestJS/Fastify) monolith + BullMQ
3. Separate microservices per domain (rejected by SRS §3.1)

## Decision
Use **Python 3.13+ with FastAPI** (`services/api`) structured as a layered **modular monolith** (`transport` → `application` → `domain` → `infrastructure`), paired with a separate **Celery worker entry point** (`services/worker`) invoking the exact same domain services.

## Consequences and trade-offs
- **Pros:** Automatic OpenAPI schema generation (`packages/contracts/openapi.json`), strict Pydantic v2 validation, async I/O for SSE/DB/HTTP, clean single-repo domain ownership, easy future extraction of heavy AI workers if scale demands.
- **Cons:** Must enforce module boundaries via discipline/tests (`import-linter` or architectural tests) so modules do not reach into each other's private ORM models; Python 3.14 wheel compatibility requires pinning Python 3.13+ tested dependencies.

## Security / privacy impact
Centralized transport error envelope prevents stack-trace/SQL leaks; Pydantic strict schemas defend against mass assignment; server-side auth/RBAC middleware runs on every protected route.

## Cost and free-tier constraints
₹0 local development and CI; API can deploy on free-tier container/PaaS hosts (e.g., Render free web service with cold-start caveats documented in `ADR-003`).

## Migration and rollback
Because domain logic is decoupled from FastAPI route handlers behind application services, framework or transport changes remain localized.

## Verification plan
Verify via Phase 1 health/readiness endpoints, OpenAPI schema snapshot tests, Ruff/Mypy static checks, and Phase 2–7 integration tests.
