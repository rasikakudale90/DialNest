# Contributing to DialNest

1. **Source of Truth:** Read [AGENTS_DialNest.md](AGENTS_DialNest.md), [DialNest_SRS.md](docs/DialNest_SRS.md), and [IMPLEMENTATION_PLAN.md](docs/implementation/IMPLEMENTATION_PLAN.md) before modifying code.
2. **Modular Monolith Boundaries:**
   - Transport routes stay thin (parse, authenticate, authorize, call application service, map response).
   - Domain modules own their tables and rules; cross-module calls go through service interfaces.
   - Workers invoke shared services—never duplicate business logic.
3. **Database Migrations:** Use forward-only Alembic migrations (`alembic -c database/alembic.ini revision -m "..."`). Never edit an already-applied migration.
4. **Configuration & Secrets:** Never hardcode secrets, tokens, or URLs. Update `.env.example` and `docs/operations/ENVIRONMENT_VARIABLES.md` whenever env vars change.
5. **Required Checks Before Commit:**
   - `ruff check` & `ruff format --check`
   - `mypy`
   - `pytest` (including tenant isolation & authorization negative tests)
   - Regenerate `packages/contracts/openapi.json` via `python scripts/export_openapi.py` whenever API routes/schemas change.
