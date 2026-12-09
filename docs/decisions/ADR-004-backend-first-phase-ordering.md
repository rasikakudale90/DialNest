# ADR-004: Backend-First Phase Ordering (Deferring Frontend & Android UI)

- **Status:** Accepted (Explicit Product-Owner Override)
- **Date:** 9 December 2026
- **Owner approval:** Product owner explicitly instructed on 9 Dec 2026 to build the backend completely first, with git commit + push after every phase, and supply UI/UX designs before frontend work starts.
- **Requirement IDs:** `SRS §20`, `SRS Part III §A`, `WEB-001..012`, `AND-001..012`

## Context
Standard SRS §20 lists Phase 3 (CRM + Web UI) and Phase 4 (Android App) interleaved with backend phases. On 9 December 2026, after reviewing the CallOS reconnaissance output, the product owner directed that the team complete the entire backend first and wait for owner-supplied UI/UX designs before building the Next.js frontend.

## Decision drivers
- Follow SRS Part III §A precedence rule #1: explicit product-owner instruction in the current conversation governs phase ordering.
- Avoid wasted or unapproved UI work by keeping `docs/design/*` on hold while still delivering clean, OpenAPI-documented, fully tested backend APIs and background workers for every P0 domain.

## Options considered
1. **Execute Backend Phases 0 → 1 → 2 → 3 (Backend) → 5 → 6 → 7 first**, committing and pushing to GitHub after each phase, then execute Frontend/Android phases once owner provides UI/UX designs. (Selected)
2. Build placeholder Next.js UI alongside backend despite owner instruction (Rejected).

## Decision
Adjust phase execution order to complete all backend phases (`Phase 0`, `Phase 1`, `Phase 2`, `Phase 3 Backend`, `Phase 5 Recording & AI Worker`, `Phase 6 Analytics/SSE/Notifications/Ops`, `Phase 7 Security Hardening/Retention/Pilot Backend Readiness`) first, with Git commit + push after every completed phase. Defer `apps/web` and `apps/android` implementation until the product owner provides UI/UX designs and approves client kickoff.

## Consequences and trade-offs
- **Pros:** Zero rework on UI/UX; rock-solid, tested, OpenAPI-contracted backend ready for any web/Android design.
- **Cons:** Browser E2E tests (`WEB-*`) and on-device Android tests (`AND-*`) remain `Deferred` until client phases execute; backend APIs must instead be rigorously verified via pytest integration, security, tenant-isolation, worker, and OpenAPI schema tests.

## Security / privacy impact
None relaxed—all server-side RBAC, tenant isolation, audit, retention, and validation rules are enforced and tested on the API and worker layers before any client exists.

## Cost and free-tier constraints
Reduces early frontend hosting churn during backend buildout (₹0).

## Migration and rollback
`packages/contracts/openapi.json` serves as the stable contract handoff when frontend work begins.

## Verification plan
Each backend phase must pass `ruff`, `mypy`, `pytest` (unit + integration + negative tenant-isolation/security tests) before Git commit and push.
