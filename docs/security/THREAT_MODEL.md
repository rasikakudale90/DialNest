# Threat Model Outline & Data Classification (Phase 0)

**Date:** 9 December 2026  
**Scope:** DialNest Backend API (`services/api`), Async Worker (`services/worker`), PostgreSQL Database, Private Object Storage, Redis Broker, and External Integrations.

---

## 1. Data Classification

| Class | Examples | Storage & Access Rules | Logging / Export Policy |
|---|---|---|---|
| **Class 4 — Secrets & Signing Material** | DB credentials, JWT secrets, Supabase service key, Gemini API key, Brevo API key, webhook HMAC secrets, storage keys | Environment variables / secret manager only. Never in Git, API responses, client bundles, or logs. | Strictly prohibited in all logs, audit payloads, and error envelopes. |
| **Class 3 — Restricted Media & Derived AI Content** | Call recordings (audio), transcripts, AI summaries, structured extractions, human corrections, signed media URLs | Private object storage + tenant-scoped DB rows. Short-lived signed URLs issued only after server-side RBAC + tenant check. | Never log audio bytes, transcript text, or signed URLs. Every access/export audited. |
| **Class 2 — Confidential Business & PII** | Customer names, phone numbers, emails, deal values, notes, employee contacts, device telemetry | Encrypted in transit (TLS) and at rest. Strictly scoped by `organization_id` and user hierarchy/role scope. | Redact PII in application logs; exports require `export` permission and audit logging. |
| **Class 1 — Internal Operational Telemetry** | Request IDs, job IDs, durations, byte sizes, retry counts, latency, error categories | Structured logs, metrics, `processing_jobs`, `audit_events`. | Safe for operator troubleshooting without exposing Class 2/3 payloads. |

---

## 2. STRIDE Threat Matrix & Mitigations

| Threat | Attack Vector | Required Backend Control | Verification |
|---|---|---|---|
| **Cross-Tenant Data Exposure (IDOR / Info Disclosure)** | Manipulated `organization_id` header/query, guessed record UUID, cross-tenant search/SSE/storage URL, stale Redis cache | Server-side membership check on every request; centralized DB tenant scoping + PostgreSQL RLS; tenant-prefixed storage keys + short-lived signed URLs; deny-by-default (`403`/`404` without disclosing existence) | Automated negative cross-tenant test suite for every entity, job, SSE stream, and media endpoint (`TEN-010`) |
| **Privilege Escalation** | Employee calling admin endpoint, custom-role admin granting permissions they don't hold, client-supplied role claim | Server-side RBAC permission + scope enforcement (`Self`, `Assigned`, `Team`, `Hierarchy`, `Org`); custom role ceiling check (`BR-02`); isolated Super Admin guard with reason-coded, time-bounded support grants | RBAC unit + API negative tests (`FR-RBAC-002`) |
| **Upload & Media Abuse** | Spoofed MIME/extension, oversized audio, path traversal filename, duplicate flood, unauthorized playback URL | Server-generated UUID object keys; magic-byte/header + size + duration validation; private quarantine prefix; idempotency keys + SHA-256 content fingerprint; rate-limited upload init | Upload security & idempotency tests (`REC-004..007`) |
| **AI Hallucination / Prompt Injection / Silent Overwrite** | Spoken prompt injection in audio, fabricated dates/amounts, AI rerun wiping human edits, unapproved external messages | Structured JSON schema validation; evidence segment/timestamp binding; confidence/uncertainty flags; immutable original AI runs + separate `review_decisions`; org autonomy approval gate | AI governance & rerun-preservation tests (`AI-009..014`) |
| **Webhook Replay & Spoofing** | Forged or replayed cloud-telephony webhook triggering duplicate ingestion | HMAC/signature verification + timestamp tolerance window + idempotency key unique constraint | Webhook security tests (`FR-CTI-002`) |
| **Worker Crash / Duplicate Billing** | Crash mid-AI job leaving stuck state or infinite retry loop burning Gemini quota | PostgreSQL transactional outbox + job lease/heartbeat + bounded exponential backoff + dead-letter terminal state + per-tenant usage safeguards | Worker crash/recovery & retry bound tests (`JOB-004..008`) |
| **Credential / Secret Leakage** | Startup with missing secrets falling back to weak defaults, stack traces leaked in 500s | Startup Pydantic fail-fast config validation; standardized safe error envelope (`code`, `message`, `request_id`) | Config startup failure test + error-envelope tests |
