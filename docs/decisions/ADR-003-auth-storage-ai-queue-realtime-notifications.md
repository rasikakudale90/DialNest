# ADR-003: Auth, Private Storage, AI (Gemini), Queue (Celery/Redis), SSE & Notifications Adapters

- **Status:** Proposed / Provisional Adapters (reconciling PRD §20.1 selections with SRS §4.2 & ₹0 constraints)
- **Date:** 9 December 2026
- **Owner approval:** Providers selected in PRD §20.1; exact hosting/push/model choices remain `PROPOSED` until ₹0 deployment validation
- **Requirement IDs:** `AUTH-001..011`, `REC-001..014`, `AI-001..016`, `JOB-001..010`, `FR-NOT-001`, `PRD §20.2–20.3`

## Context
PRD §20.1 specifies Supabase Auth, Private Supabase Storage, Celery + Redis, Google Gemini, SSE, and Brevo under a strict **₹0 spend policy**, while noting unresolved conflicts around Render's lack of a free always-on worker and Brevo's unverified free-tier push support. SRS §4.2 requires isolating every external vendor behind an adapter interface so no unapproved vendor causes lock-in or breaks offline/CI testing.

## Decision drivers
- Zero hardcoded secrets or vendor lock-in; full local Docker/CI testability at ₹0.
- Durable job execution (`JOB-001..010`) where Redis is *only* a transient broker and PostgreSQL is the durable source of truth.
- Evidence-linked, versioned, uncertainty-aware AI processing (`FR-AI-001..006`) without ever exposing secrets or audio bytes in queues/logs.
- Explicit documentation of ₹0 free-tier ceilings and unresolved hosting/push gaps.

## Options considered
1. **Interface-driven adapters** for Auth, Storage, AI, Queue, SSE, and Notifications with real Supabase/Gemini/Brevo implementations + local/test equivalents gated strictly by `APP_ENV`. (Selected)
2. Hardcoding Supabase/Gemini/Brevo SDK calls directly inside CRM and Recording services (Rejected by SRS §3.3 & §11.1).

## Decision
Implement strict infrastructure adapter protocols in `services/api/src/dialnest/infrastructure/`:
1. **Identity Adapter:** Verifies Supabase Auth JWTs via JWKS/JWT secret server-side (and resolves DialNest `users` + `organization_memberships` + `roles` in PostgreSQL). A deterministic local/test verifier may run *only* when `APP_ENV in {"local", "test"}` and is blocked from starting in `staging`/`production`.
2. **Private Storage Adapter:** S3-compatible / Supabase Storage private bucket client issuing short-lived pre-signed upload and playback URLs (`<= 15 min` default), plus local filesystem storage driver strictly for `APP_ENV in {"local", "test"}`.
3. **Queue & Durable Outbox:** PostgreSQL `processing_jobs` / `outbox_events` table + **Celery + Redis** broker. Audio bytes are *never* pushed into Redis payloads; jobs carry only `job_id`, `organization_id`, and `recording_id`. Stale-lease reaper recovers crashed workers.
4. **AI Provider Adapter (`Google Gemini`):** Configurable via `AI_PROVIDER=gemini` and `AI_MODEL` env vars (never hardcoded). Prompts are versioned, outputs validated against strict Pydantic schemas requiring `evidence_segments` and `confidence` / `uncertainty_reason`, and human corrections are persisted separately in `review_decisions` so AI reruns never overwrite human-verified CRM data. Includes a deterministic mock/fixture adapter for CI tests.
5. **Real-Time (`SSE`):** `/api/v1/events/stream` backed by durable PostgreSQL `notification_events` / outbox + Redis pub/sub wakeups, validating tenant/user scope before streaming minimal event envelopes (`Last-Event-ID` cursor replay supported).
6. **Notifications (`Brevo` Email + Push Adapter Interface):** Brevo transactional email adapter for email digests/alerts. **Mobile/Web Push remains `OPEN`** per PRD §20.3 until Brevo's free-tier push channel is validated against ₹0 limits (FCM remains the documented no-cost fallback candidate behind the `PushProvider` protocol).
7. **Hosting Conflict Record (`Render` Worker):** Local Docker Compose runs API + Celery worker + Postgres + Redis cleanly at ₹0. Deployed free worker hosting remains **Open/Unresolved** because Render free web services sleep and do not offer a free dedicated background worker; deployment ADR/runbook will document viable ₹0 topologies (or require owner sign-off before production pilot).

## Consequences and trade-offs
- **Pros:** Complete backend runs and passes 100% of integration/worker tests locally and in CI with zero external paid accounts required, while seamlessly binding to Supabase, Gemini, Redis, and Brevo via `.env` variables.
- **Cons:** Free-tier quotas (Supabase 500 MB DB / 1 GB storage, Gemini RPM/RPD limits, sleeping hosts) require explicit `FR-OPS-001..002` capacity safeguards.

## Security / privacy impact
Enforces `SEC-001..015`: private storage, signed URLs, no audio in Redis/logs, server-side JWT verification, rate limits, and prompt-version provenance.

## Cost and free-tier constraints
Strictly ₹0 during development and CI. Production pilot requires owner review of free-tier ceilings before onboarding real customer audio.

## Verification plan
Unit tests for every adapter contract, worker crash/retry/idempotency tests, and mock-free PostgreSQL/Redis integration tests in Phase 5 & 6.
