# DialNest Repository Audit (Phase 0)

- **Audit Date:** 9 December 2026
- **Workspace Path:** `e:\DialNest`
- **Target Remote:** `https://github.com/rasikakudale90/DialNest.git`

---

## 1. Observed Repository State

- **Git Status:** No `.git` directory existed at audit time (`fatal: not a git repository`). The target GitHub repository (`rasikakudale90/DialNest.git`) is currently empty (`0` refs/commits).
- **Existing Files:**
  - `AGENTS_DialNest.md` — Engineering guardrails, architecture rules, security/AI integrity rules, and agent instructions.
  - `docs/DialNest_PRD.md` (v1.2, 1,118 lines) — Product baseline, P0/P1/P2 scope, ₹0 constraint, PRD §20.1 confirmed stack choices & unresolved provider conflicts.
  - `docs/DialNest_SRS.md` (v2.1, 2,564 lines) — Implementation contract (Part I), preserved v1.1 SRS baseline (Part II), v2.0/v2.1 addenda (Part III).
  - `docs/competitor-research/callos/*` (7 files) — Completed supervised read-only reconnaissance of `https://callos.in/` with customer/org PII redacted.
  - `docs/design/*` (4 files) — Reference drafts explicitly marked **On Hold / Owner-Deferred** per product-owner instruction until backend completion.
- **Application Code / Migrations / Tests:** None exist yet.

---

## 2. Observed Local Toolchain & Runtime Versions

| Tool | Observed Version / Path | Notes & Risks |
|---|---|---|
| Git | `2.54.0.windows.1` | Author configured (`user.name=Rasika`, `user.email=rasikakudale90@gmail.com`). |
| Python | `3.14.6` (`C:\Python314\python.exe`) & `3.13` (`C:\Program Files\Python313\python.exe`) | Python 3.13 has wider prebuilt C-extension wheel coverage (e.g., `psycopg`, `asyncpg`, `cryptography`, `pydantic-core`). Target Python `>=3.13` and validate wheel installs inside a dedicated `.venv`. |
| pip | `26.1.2` | Available; `uv` is not installed. |
| Docker | `29.9.3` (build `5457199`) | Installed; note `.docker/config.json` permission warning under sandboxed shell—test Docker Compose commands directly when needed. |
| Node.js | `v24.19.0` | Installed; `pnpm` is not installed (frontend deferred per owner instruction anyway). |

---

## 3. Existing Conventions, Risks & Constraints

1. **Owner-Approved Backend-First Ordering:** Per product owner direction (9 Dec 2026), all backend phases (API, database, migrations, auth/RBAC/tenancy, CRM, recording intake/lifecycle, Celery/Gemini AI worker, analytics, SSE, notifications, audit/retention/deletion, OpenAPI contracts, and automated tests) will be completed first. Frontend (`apps/web`) and Android (`apps/android`) wait until the owner provides UI/UX designs.
2. **PRD vs. SRS Stack Alignment:** [DialNest_PRD.md §20.1](../DialNest_PRD.md#L1029-L1050) confirms Python + FastAPI, PostgreSQL/Supabase, Supabase Auth, Private Supabase Storage, Celery + Redis, Google Gemini, SSE, and Brevo (email), while flagging ₹0 conflicts (Brevo push compatibility and free dedicated worker hosting on Render). [DialNest_SRS.md §4.2](../DialNest_SRS.md#L263-L282) requires ADRs in `docs/decisions/` with adapter boundaries so no external vendor causes lock-in or violates ₹0 limits.
3. **Strict Security & Data Hygiene:** No `.env`, credentials, tokens, or real customer PII may ever be committed. `.gitignore`, `.env.example`, and `docs/operations/ENVIRONMENT_VARIABLES.md` must be initialized in Phase 1 before any runtime code.
4. **No Destructive Changes:** Preserve all existing docs (`AGENTS_DialNest.md`, `DialNest_PRD.md`, `DialNest_SRS.md`, `docs/competitor-research/callos/*`, `docs/design/*`).

---

## 4. Proposed Repository Structure (Phase 1 Target — Backend-First)

Initialize the canonical monorepo layout from `DialNest_SRS.md §5.1` incrementally—creating backend, database, contract, test, infrastructure, and docs directories as code is written (no empty placeholder folders):
- `services/api/` — FastAPI modular monolith (transport, application, domain, infrastructure).
- `services/worker/` — Celery asynchronous worker reusing shared domain/infrastructure services (no duplicated business rules).
- `database/migrations/` — Alembic ordered forward-only PostgreSQL migrations + `database/seeds/` synthetic fixtures.
- `packages/contracts/` — Exported OpenAPI specification (`openapi.json`) generated from FastAPI.
- `infrastructure/docker/` — `docker-compose.yml` for local PostgreSQL + Redis + API + Worker.
- `tests/` — Cross-cutting integration, security, and tenant-isolation test suites.
- `docs/decisions/`, `docs/architecture/`, `docs/operations/`, `docs/runbooks/`, `docs/security/`, `docs/implementation/`.
