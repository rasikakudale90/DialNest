# ADR-002: PostgreSQL Database, Forward-Only Migrations & Tenant Isolation

- **Status:** Accepted (aligned with PRD §20.1 & SRS §8)
- **Date:** 9 December 2026
- **Owner approval:** Confirmed PostgreSQL/Supabase in PRD §20.1
- **Requirement IDs:** `TEN-001..011`, `DAT-001..010`, `FR-GOV-003`, `SRS §8`

## Context
DialNest is a multi-tenant CRM and call intelligence platform with relational hierarchies (organizations, teams, roles, accounts, contacts, leads, deals, pipeline stages, recordings, transcripts, AI runs, human reviews, audit trails). Tenant isolation must hold across APIs, DB queries, background workers, search, analytics, and storage.

## Decision drivers
- Transactional integrity for CRM relationships, stage history, outbox jobs, and financial minor-unit amounts.
- Non-guessable UUID primary keys and strict `organization_id` ownership on every tenant-scoped table.
- Deterministic, forward-only schema migrations testable against clean PostgreSQL in CI.
- Defense-in-depth tenant isolation (application repository scoping + PostgreSQL Row-Level Security policies).

## Options considered
1. **PostgreSQL + SQLAlchemy 2.0 + Alembic + Centralized Tenant Context + PostgreSQL RLS policies** (Selected)
2. Application-level scoping only without DB RLS
3. Schema-per-tenant or database-per-tenant (rejected: operationally heavy at ₹0 free tier)

## Decision
Use **PostgreSQL** (local Docker PostgreSQL for dev/CI; Supabase PostgreSQL for cloud deployment) with **SQLAlchemy 2.0** and **Alembic** (`database/migrations/`). Enforce tenant isolation through **two layers**:
1. **Trusted Application Boundary:** Every tenant-scoped repository method requires an explicit verified `TenantContext(organization_id, actor_id, ...)` resolved server-side from active membership—never from raw client headers without membership verification.
2. **Database RLS Defense-in-Depth:** Generate PostgreSQL RLS policies (`SET LOCAL app.current_organization_id = ...` inside transaction scope, reset cleanly per transaction so pooled connections never leak state) plus `FORCE ROW LEVEL SECURITY` on tenant tables for non-bypass application DB roles.

## Consequences and trade-offs
- **Pros:** Even if a future query forgets a `WHERE organization_id = ...` filter, RLS blocks cross-tenant reads/writes when using the scoped DB role. Transaction-local `SET LOCAL` avoids PgBouncer/pool session leakage.
- **Cons:** Platform Super Admin / cross-tenant worker lookup paths must use explicit, audited service boundaries and never share the untrusted path. Requires negative cross-tenant integration tests on every entity.

## Security / privacy impact
Directly mitigates `TEN-001..011` and IDOR threats. Soft deletion is permitted only where history/audit requires it (`archive`), while `FR-GOV-002` deletion requests execute real erasure of Class 2/3 data per retention policy.

## Cost and free-tier constraints
Compatible with ₹0 local Docker Postgres and Supabase Free Tier (500 MB DB ceiling—documented in operational monitoring).

## Migration and rollback
Forward-only Alembic migrations under `database/migrations/`; never edit applied migrations. CI tests `alembic upgrade head` on a clean database.

## Verification plan
Automated negative cross-tenant tests attempting Tenant A access to Tenant B records, search, exports, jobs, and RLS bypass checks in Phase 2–7.
