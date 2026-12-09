# DialNest Backend-First Implementation Plan

**Version:** 1.0 (Phase 0 Baseline)  
**Date:** 9 December 2026  
**Authority:** [DialNest SRS v2.1](../DialNest_SRS.md), [DialNest PRD v1.2](../DialNest_PRD.md), [AGENTS_DialNest.md](../../AGENTS_DialNest.md), and Product Owner Direction (complete backend phases first with Git commit + push after every phase; defer frontend/UI until owner supplies UI/UX designs).

---

## Phase Sequence Overview

| Phase | Scope | Key Deliverables | Exit Gate & Git Milestone |
|---|---|---|---|
| **Phase 0** | Audit, Plan, ADRs, Traceability, Threat Model | `REPOSITORY_AUDIT.md`, `IMPLEMENTATION_PLAN.md`, `REQUIREMENTS_TRACEABILITY.md`, `ADR-001..004`, `THREAT_MODEL.md` | All baseline decisions & conflicts documented; `git init`, commit, push to `origin/main` |
| **Phase 1** | Backend Repository Foundation & Dev Env | Monorepo backend layout (`services/api`, `services/worker`, `database/`, `packages/contracts/`, `infrastructure/docker/`), strict env config + startup fail-fast validation, `.env.example`, `.gitignore`, FastAPI health/readiness + OpenAPI error envelope, Celery+Redis worker scaffold, Alembic baseline, Ruff/Mypy/Pytest CI workflow, `ENVIRONMENT_VARIABLES.md` | Fresh setup runs cleanly; lint, type-check, unit & health tests pass; no hardcoded secrets; commit & push |
| **Phase 2** | Identity, Org, Hierarchy, RBAC & Tenant Isolation | `organizations`, `users`, `organization_memberships`, `teams` (hierarchy tree), `invitations`, `roles`, `permissions`, `role_permissions`, `audit_events`; Supabase Auth JWT/JWKS verifier + local/test verifier gated by `APP_ENV`; active-org resolver; RBAC ceiling & scope engine (`self`, `assigned`, `team`, `hierarchy`, `org`); Super Admin separation + audited support grant; DB RLS/scoping & negative cross-tenant test suite | Cross-tenant negative tests pass on every Phase 2 resource; privilege escalation & suspended-member tests pass; commit & push |
| **Phase 3** | Core Universal CRM & Follow-up Backend | `pipelines`, `pipeline_stages`, `accounts`, `contacts`, `leads`, `opportunities`, `activities`, `tasks`, `dispositions`, `excluded_numbers` (optional flag/table), custom field JSON schema validation; full CRUD + search/filter/sort/pagination; stage history & transition rules; duplicate detection & history-preserving merge; customer chronological timeline API (incl. Contact Timeline summary); CSV/Excel bulk employee & CRM preview/commit validation; full integration & scope tests | All CRM P0 flows persist in PostgreSQL, enforce server-side RBAC/tenant scope, handle optimistic concurrency, and pass integration + tenant-isolation tests; commit & push |
| **Phase 5** *(Backend)* | Recording Intake, Lifecycle, Durable Outbox & Gemini AI Worker | `recording_uploads`, `recordings` (state machine), `processing_jobs` (transactional outbox + lease/heartbeat + bounded exponential backoff + dead-letter/manual retry), `transcripts`, `transcript_segments`, `ai_analysis_runs`, `ai_insights` (evidence refs + confidence/uncertainty), `review_decisions` (human correction provenance & AI rerun protection), `ai_autonomy_policies`, `ai_approval_queue`; Private Storage adapter (short-lived signed upload/playback URLs, checksum/MIME/size validation, idempotent finalize); Gemini adapter (versioned prompts, structured JSON + evidence timestamps); pilot-gated cloud telephony webhook receiver contract (`FR-CTI-002` idempotency) | End-to-end upload → validation → outbox → Celery → Gemini adapter (mocked in CI + real adapter contract) → evidence-linked summary + human correction survival test pass; crash/retry & cross-tenant media tests pass; commit & push |
| **Phase 6** | Analytics, SSE Real-Time, Notifications & Operational Visibility | Role-scoped analytics service (pipeline, call volume/duration, follow-up/overdue, processing health, explicit `unavailable` vs `0` semantics, freshness/scope metadata, permissioned & audited exports); SSE event stream (`/api/v1/events/stream`) with auth, tenant filtering, reconnect cursor, and heartbeat; durable `notifications` + delivery attempts + Brevo email adapter (push behind interface); operator usage/duration/AI cost metering & capacity safeguard limits (`FR-OPS-001..004`); audit log query API | Zero cross-tenant SSE/analytics leaks; export permission & audit tests pass; notification retry/idempotency tests pass; commit & push |
| **Phase 7** | Security Hardening, Retention/Deletion, Runbooks & Backend Release Readiness | Retention policies, legal holds, and cascading deletion jobs (source recording + transcripts + AI runs + exports + audit evidence); rate limiting & security regression suite (IDOR, mass assignment, replay, header/secret checks); OpenAPI contract export (`packages/contracts/openapi.json`); architecture docs (`SYSTEM_OVERVIEW.md`, `DATA_MODEL.md`, `RECORDING_PIPELINE.md`, `AI_PIPELINE.md`), `DEPLOYMENT.md`, `BACKUP_RESTORE.md`, and `docs/runbooks/*`; full Phase 0–7 verification pass | All P0 backend requirements `Verified` in RTM; full pytest + ruff + mypy + security + migration CI suite passes cleanly; commit & push |
| **Phase 4 & 8** *(Deferred per Owner)* | Web Frontend (`apps/web`), Android (`apps/android`), P1/P2 | Executed **after** backend completion once product owner supplies Web UI/UX designs and confirms Android/Kotlin scope | Blocked on owner UI/UX designs |

---

## Module Ownership & P0 Requirement Mapping

| Backend Module (`services/api/src/dialnest/modules/*`) | Owned Entities / Responsibilities | Mapped P0 Requirement IDs |
|---|---|---|
| `identity` | Auth token verification, user identity mapping, session invalidation policy | `FR-ONB-001`, `AUTH-001..004`, `AUTH-008`, `SEC-003` |
| `organizations` | Tenants, org settings/locale/working hours, lifecycle state, invitations, bulk CSV onboarding | `FR-ADM-001..003`, `FR-ONB-001..002`, `FR-ORG-001`, `ORG-001..009` |
| `rbac` | Predefined + custom roles, permission catalogue, scope resolver, escalation guards | `FR-RBAC-001..003`, `AUTH-005..012` |
| `tenancy` | Request/job tenant context resolution, PostgreSQL session/RLS enforcement, cross-tenant denial | `FR-GOV-003`, `TEN-001..011` |
| `crm` | Leads, contacts, accounts, deals/opportunities, pipelines/stages, activities, tasks, timeline, dedup/merge | `FR-CRM-001..008`, `CRM-001..015`, `PROPOSED-CRM-009` |
| `recordings` | Upload sessions, file validation, duplicate detection, matching review, private signed URLs, state machine | `FR-CALL-001..006`, `FR-CTI-002`, `REC-001..014` |
| `ai_intelligence` | Outbox job enqueue, Gemini adapter orchestration, transcripts, insights, evidence links, corrections, autonomy/approvals | `FR-AI-001..006`, `AI-001..016`, `AIC-001..004` |
| `analytics` | Role-scoped dashboards, period metrics, `unavailable` vs `0`, freshness, audited exports | `FR-AN-001`, `FR-AN-003`, `ANA-001..006`, `DAT-008..010` |
| `notifications` | Notification intent, user preferences, SSE stream, Brevo email adapter, delivery retries | `FR-NOT-001`, `SRS §13.3` |
| `governance` | Immutable audit events, retention schedules, legal holds, deletion workflows, Super Admin support grants | `FR-GOV-001..005`, `FR-ADM-002`, `SEC-010..015` |
| `operations` | Usage metering, capacity safeguards, health/readiness, correlation IDs, worker job inspection | `FR-OPS-001..002`, `JOB-001..010`, `OPS-001..008` |

---

## Quality & Verification Discipline (Every Phase)

1. **Test-First Vertical Slices:** Every endpoint ships with Pydantic request/response schemas, server-side RBAC + tenant checks, PostgreSQL persistence, structured error envelope (`code`, `message`, `request_id`, `field_errors`), audit events (where material), unit tests, API integration tests, and **negative cross-tenant / privilege-escalation tests**.
2. **Quality Gate Before Every Phase Commit:** Run `ruff check`, `ruff format --check`, `mypy`, `pytest` (including tenant-isolation & migration tests), and secret checks before committing.
3. **Git Workflow:** After every completed phase passes its exit gate, commit cleanly with a descriptive phase commit message and push to `https://github.com/rasikakudale90/DialNest.git`.
