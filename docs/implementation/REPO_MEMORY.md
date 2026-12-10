# DialNest Repository Memory (Session Handoff)

**Last Synced Commit:** `c7d52e4` (`main` at `https://github.com/rasikakudale90/DialNest.git`)  
**Owner Addressing Rule (`AGENTS_DialNest.md §8`):** Always address the user as **`Rasika Babe`** in every reply.

---

## 1. Current Project State
- **Backend (`services/api`, `services/worker`, `database/`):** Complete, built, and verified for all P0 SRS requirements.
- **Web Frontend (`apps/web`):** Phases A–G implemented in Next.js 15 App Router + TypeScript + Tailwind CSS v4 using `docs/DESIGN_TOKEN.md` & `docs/DialNest_FRONTEND.md`, verified via `typecheck`, `lint`, `vitest`, and `next build`.
- **Android (`apps/android`):** Intentionally deferred until target device/OEM matrix confirmation.
- **Competitor Reference:** Read-only CallOS crawl artifacts live under `docs/competitor-research/callos/`. Provisional docs in `docs/design/` are marked **ON HOLD** until owner designs arrive.

---

## 2. Key Architecture & Invariants
- **Tenancy & RLS:** Every tenant-owned table has non-null `organization_id` and PostgreSQL Row-Level Security bound to `NULLIF(current_setting('app.current_organization_id', true), '')::uuid` (hardened in migration `20261209_0008`). Never trust raw client org claims without server-side membership/support-grant verification.
- **AI Governance:** `ProcessingJob` acts as transactional outbox (`queued` -> Celery worker / `dialnest.ai.dispatch_outbox`). Human transcript/insight corrections (`ReviewDecision`) MUST NEVER be overwritten on AI reruns or manual retries (`POST /api/v1/recordings/{id}/retry`).
- **Security & Rate Limiting:** Sliding-window rate limiter (`infrastructure/rate_limiter.py`), HMAC-SHA256 + `±300s` replay guard on webhooks (`integrations_service.py`), formula-safe CSV export (`core/csv_utils.py`), redacting structured JSON logging, and standardized `ErrorEnvelope`.
- **Windows Environment Notes:**
  - `pytest` and `uvicorn` asyncio loops hang inside the Windows standard sandbox (`_fallback_socketpair` restriction); run `pytest` and `scripts/run_postman_tests.py` outside sandbox (`BypassSandbox: true`).
  - `ruff`, `mypy`, `alembic --sql`, and `export_openapi.py` run cleanly inside the standard sandbox.

---

## 3. Essential Verification Commands
- **Lint, format & types:**
  `e:\DialNest\.venv\Scripts\ruff.exe check services tests database scripts`
  `e:\DialNest\.venv\Scripts\ruff.exe format --check services tests database scripts`
  `e:\DialNest\.venv\Scripts\mypy.exe services/api/src services/worker/src scripts/run_postman_tests.py`
- **Unit, integration, isolation & security suite:**
  `e:\DialNest\.venv\Scripts\pytest.exe -v`
- **Live HTTP API Postman/Newman suite (63 requests, 84 assertions):**
  `e:\DialNest\.venv\Scripts\python.exe scripts/run_postman_tests.py`
- **OpenAPI contract sync:**
  `e:\DialNest\.venv\Scripts\python.exe scripts/export_openapi.py`
- **Offline SQL DDL check:**
  `alembic -c database/alembic.ini upgrade head --sql` (with `APP_ENV=test` and `AUTH_JWT_SECRET` set).
