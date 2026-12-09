# DialNest

**Sales-first, India-first multi-tenant CRM and AI Call Intelligence platform.**

> **Current Build Focus:** Backend Phases (API, database, migrations, RBAC/tenancy, CRM, recording intake & lifecycle, Celery/Gemini AI worker, analytics, SSE, audit/retention). Web (`apps/web`) and Android (`apps/android`) clients begin after backend completion per [ADR-004](docs/decisions/ADR-004-backend-first-phase-ordering.md).

## Architecture Summary

- **API (`services/api`):** Python + FastAPI modular monolith (`transport` → `application` → `domain` → `infrastructure`), enforcing server-side authentication, RBAC, and tenant isolation.
- **Worker (`services/worker`):** Celery + Redis asynchronous processor sharing domain services with the API (no duplicated business rules).
- **Database (`database/`):** PostgreSQL with forward-only Alembic migrations and tenant Row-Level Security (RLS) defense-in-depth.
- **Contracts (`packages/contracts`):** Auto-exported OpenAPI v3 specification (`openapi.json`).
- **Documentation (`docs/`):** [PRD v1.2](docs/DialNest_PRD.md), [SRS v2.1](docs/DialNest_SRS.md), [Backend Implementation Plan](docs/implementation/IMPLEMENTATION_PLAN.md), [ADRs](docs/decisions/), [CallOS Research](docs/competitor-research/callos/CALLOS_CRAWL_SUMMARY.md), and [Threat Model](docs/security/THREAT_MODEL.md).

## Local Quick Start (Backend)

1. Copy `.env.example` to `.env` and adjust values if needed (never commit `.env`).
2. Start local PostgreSQL & Redis (optional for unit tests, required for DB/worker integration):
   ```powershell
   docker compose -f infrastructure/docker/docker-compose.yml up -d postgres redis
   ```
3. Create and activate the Python 3.13 virtual environment:
   ```powershell
   & "C:\Program Files\Python313\python.exe" -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -e "services/api[dev]" -e "services/worker"
   ```
4. Run database migrations:
   ```powershell
   alembic -c database/alembic.ini upgrade head
   ```
5. Start the API and Worker in separate terminals:
   ```powershell
   uvicorn dialnest_api.main:app --app-dir services/api/src --reload --port 8000
   celery -A dialnest_worker.celery_app:celery_app worker --loglevel=info
   ```
6. Run quality checks and tests:
   ```powershell
   ruff check services database tests scripts
   mypy services/api/src services/worker/src
   pytest
   ```
