# DialNest Web Frontend Implementation Plan (Phase A Discovery)

**Date:** 2026-12-10  
**Target:** `apps/web` — Next.js App Router + TypeScript + Tailwind CSS  
**Authorities:**
1. [DialNest SRS v2.1](../DialNest_SRS.md) (Product behavior, P0/P1 scope, security, UX states)
2. [AGENTS_DialNest.md](../../AGENTS_DialNest.md) (Engineering & security rules)
3. [DESIGN_TOKEN.md](../DESIGN_TOKEN.md) (SaaSlu-inspired visual source of truth)
4. [DialNest_FRONTEND.md](../DialNest_FRONTEND.md) (Frontend architecture, motion, and phased delivery)
5. [OpenAPI Contract](../../packages/contracts/openapi.json) (81 verified backend endpoints)

> **Design Reference Note:** The Dribbble URL (`27740582-SaaSlu-CRM-Sales-Pipeline-Admin-Dashboard-UI-React-19`) is gated behind an anti-bot CAPTCHA challenge. Per safety rules, no CAPTCHA bypass was attempted; all visual tokens, surface rules, typography scale, spacing, and component guidelines are taken strictly from `docs/DESIGN_TOKEN.md` and `docs/DialNest_FRONTEND.md`.

---

## 1. Backend API & Auth Contract Discovery

- **API Base:** `NEXT_PUBLIC_API_BASE_URL` (default `http://localhost:8000`) + `/api/v1`
- **Authentication:** `Authorization: Bearer <JWT>` verified by `dialnest_api` (Supabase Auth JWKS in production/staging; local HS256 JWT supported when `AUTH_ALLOW_LOCAL_HS256=true` for local/test workflows).
- **Tenant Context:** `X-Organization-Id: <uuid>` header on all organization-scoped requests; optional `X-Support-Grant-Id: <uuid>` for audited Platform Super Admin support grants.
- **Error Envelope (`services/api/src/dialnest_api/core/errors.py`):**
  ```json
  {
    "error": {
      "code": "STRING_CODE",
      "message": "Human-readable message",
      "request_id": "uuid-or-trace-id",
      "field_errors": [{ "field": "name", "message": "Reason", "code": "CODE" }]
    }
  }
  ```
- **Real-time Updates:** `GET /api/v1/events/stream` (SSE) filtered by authenticated actor and active `X-Organization-Id`.

### Endpoint-to-Screen Mapping (81 Verified OpenAPI Endpoints)

| Domain / Screen | Endpoints Consumed |
|---|---|
| **Auth & Session** | `GET /api/v1/auth/me`, `GET /api/v1/health/live`, `GET /api/v1/health/ready` |
| **Workspaces & Onboarding** | `GET /api/v1/organizations/mine`, `POST /api/v1/organizations`, `GET /api/v1/organizations/current`, `PATCH /api/v1/organizations/current`, `POST /api/v1/invitations/accept` |
| **Dashboard Overview** | `GET /api/v1/analytics/summary`, `GET /api/v1/crm/leads`, `GET /api/v1/crm/opportunities`, `GET /api/v1/crm/tasks`, `GET /api/v1/calls`, `GET /api/v1/notifications` |
| **CRM — Leads** | `GET /api/v1/crm/leads`, `POST /api/v1/crm/leads`, `GET /api/v1/crm/leads/{lead_id}`, `PATCH /api/v1/crm/leads/{lead_id}`, `POST /api/v1/crm/leads/{lead_id}/convert` |
| **CRM — Contacts** | `GET /api/v1/crm/contacts`, `POST /api/v1/crm/contacts`, `GET /api/v1/crm/contacts/{contact_id}`, `PATCH /api/v1/crm/contacts/{contact_id}`, `POST /api/v1/crm/contacts/import-preview`, `POST /api/v1/crm/contacts/import-commit`, `POST /api/v1/crm/contacts/merge` |
| **CRM — Accounts** | `GET /api/v1/crm/accounts`, `POST /api/v1/crm/accounts`, `GET /api/v1/crm/accounts/{account_id}`, `PATCH /api/v1/crm/accounts/{account_id}` |
| **Pipeline & Deals** | `GET /api/v1/crm/pipelines`, `POST /api/v1/crm/pipelines`, `POST /api/v1/crm/pipelines/{pipeline_id}/stages`, `GET /api/v1/crm/opportunities`, `POST /api/v1/crm/opportunities`, `GET /api/v1/crm/opportunities/{opportunity_id}`, `PATCH /api/v1/crm/opportunities/{opportunity_id}`, `POST /api/v1/crm/opportunities/{opportunity_id}/stage` |
| **Timeline, Activities & Tasks** | `GET /api/v1/crm/records/{entity_type}/{entity_id}/timeline`, `POST /api/v1/crm/activities`, `GET /api/v1/crm/tasks`, `POST /api/v1/crm/tasks`, `PATCH /api/v1/crm/tasks/{task_id}`, `GET /api/v1/crm/export`, `GET /api/v1/crm/dispositions`, `GET/POST /api/v1/crm/excluded-numbers` |
| **Calls & Recordings** | `GET /api/v1/calls`, `POST /api/v1/calls`, `GET /api/v1/calls/{call_id}`, `GET /api/v1/recordings`, `GET /api/v1/recordings/{recording_id}`, `POST /api/v1/recordings/upload-sessions`, `PUT /api/v1/recordings/local-upload/{storage_key}`, `POST /api/v1/recordings/{recording_id}/finalize`, `POST /api/v1/recordings/{recording_id}/match`, `GET /api/v1/recordings/{recording_id}/playback-url`, `GET /api/v1/recordings/local-playback/{storage_key}`, `POST /api/v1/recordings/{recording_id}/retry`, `PUT /api/v1/recordings/device-authorization` |
| **AI Intelligence & Approvals** | `GET /api/v1/ai/recordings/{recording_id}/intelligence`, `PATCH /api/v1/ai/segments/{segment_id}/correction`, `PATCH /api/v1/ai/insights/{insight_id}/correction`, `GET /api/v1/ai/approvals`, `POST /api/v1/ai/approvals/{item_id}/decision`, `GET /api/v1/ai/autonomy-policies/{action_class}`, `PUT /api/v1/ai/autonomy-policies` |
| **Team, Roles & Onboarding** | `GET /api/v1/teams`, `POST /api/v1/teams`, `PATCH /api/v1/teams/{team_id}`, `GET /api/v1/memberships`, `PATCH /api/v1/memberships/{membership_id}`, `PUT /api/v1/memberships/{membership_id}/roles`, `GET /api/v1/invitations`, `POST /api/v1/invitations`, `POST /api/v1/invitations/{invitation_id}/revoke`, `GET /api/v1/roles`, `POST /api/v1/roles`, `GET /api/v1/roles/permissions`, `POST /api/v1/onboarding/employees/import-preview`, `POST /api/v1/onboarding/employees/import-commit` |
| **Analytics & Notifications** | `GET /api/v1/analytics/summary`, `GET /api/v1/analytics/export`, `GET /api/v1/notifications`, `POST /api/v1/notifications/{notification_id}/read`, `PUT /api/v1/notifications/preferences`, `GET /api/v1/events/stream` |
| **Settings, Integrations & Governance** | `GET /api/v1/integrations/telephony`, `PUT /api/v1/integrations/telephony/{provider}`, `GET /api/v1/audit-events`, `GET /api/v1/governance/retention-policy`, `PUT /api/v1/governance/retention-policy`, `POST /api/v1/governance/retention-sweep`, `GET /api/v1/governance/deletion-requests`, `POST /api/v1/governance/recordings/{recording_id}/delete`, `POST /api/v1/governance/recordings/{recording_id}/legal-hold`, `GET /api/v1/operations/usage` |
| **Platform Super Admin** | `GET /api/v1/platform/operations/overview`, `GET /api/v1/platform/organizations`, `PATCH /api/v1/platform/organizations/{organization_id}/lifecycle`, `PUT /api/v1/platform/organizations/{organization_id}/capacity-policy`, `POST /api/v1/platform/support-grants`, `POST /api/v1/platform/support-grants/{grant_id}/revoke` |

### Missing / External Dependencies (Honest Disclosure)
1. **Identity Provider Sign-In UI:** `dialnest_api` verifies Supabase OIDC/JWKS tokens (or local HS256 JWTs in dev/test). When Supabase public keys (`NEXT_PUBLIC_SUPABASE_URL` / `NEXT_PUBLIC_SUPABASE_ANON_KEY`) are not configured, `/auth/sign-in` will support standard token/dev-session sign-in cleanly without faking production auth.
2. **Push Notifications:** `PUSH_PROVIDER=disabled` in backend; web uses in-app notification inbox + SSE stream + email preferences.
3. **Specific Cloud Telephony Vendor UI:** Generic `PUT /api/v1/integrations/telephony/{provider}` is implemented; vendor-specific OAuth/setup wizards await vendor selection.

---

## 2. Next.js App Router Route Map

- **`(public)`:** `/`, `/auth/sign-in`, `/auth/invite/[token]`, `/privacy`, `/terms`
- **`(auth)`:** `/workspaces`, `/onboarding/setup`
- **`(org)` (Workspace Shell):**
  - `/dashboard`
  - `/crm/leads`, `/crm/leads/[id]`
  - `/crm/contacts`, `/crm/contacts/[id]`
  - `/crm/accounts`, `/crm/accounts/[id]`
  - `/crm/deals` (Pipeline Board + Table toggle)
  - `/crm/records/[type]/[id]` (Unified timeline)
  - `/tasks`
  - `/calls`, `/calls/[id]` (Recording upload, playback, transcript, AI intelligence)
  - `/ai/approvals`
  - `/analytics`
  - `/notifications`
  - `/settings/organization`, `/settings/team`, `/settings/roles`, `/settings/ai-policy`, `/settings/integrations`, `/settings/governance`
- **`(platform-admin)`:** `/admin/tenants`, `/admin/operations`, `/admin/support-access`

---

## 3. Phased Delivery Plan (Commit + Push After Each Phase)

- **Phase A (Done):** Repository & API discovery, OpenAPI mapping, and implementation plan.
- **Phase B:** Scaffold `apps/web` (Next.js 15 App Router, TypeScript strict, Tailwind CSS, `lucide-react`, `lenis`, `gsap`, `vitest` + `@testing-library/react`), CSS design tokens (`DESIGN_TOKEN.md`), SaaSlu-inspired App Shell (muted teal `#477F99` sidebar, `#F5F5FA` canvas, `#FFFFFF` cards with `#8586AF` fine borders), shared UI primitives, and baseline unit/component tests.
- **Phase C:** Auth, session management, `/api/v1/auth/me`, organization switcher, tenant-scoped cache clearing, invitation acceptance, onboarding, RBAC permission guards, and isolated `(platform-admin)` shell.
- **Phase D:** Owner Dashboard (`/dashboard`) + Core CRM (Leads, Contacts, Accounts, Pipeline/Deals, Unified Timeline, Tasks) with real API CRUD, search/filter/pagination, CSV import/export, and validation/error states.
- **Phase E:** Calls & Recordings (`/calls`, `/calls/[id]`) + Upload/Finalize/Match/Playback/Retry + AI Intelligence (transcript segments, evidence links, human correction survival, `/ai/approvals` queue).
- **Phase F:** Team & Hierarchy, Roles & Permissions, Bulk Employee CSV Onboarding, Analytics & CSV Export, Notifications + SSE, Settings/Integrations/Governance, and Platform Super Admin views.
- **Phase G:** Motion polish (GSAP microinteractions, palette-aware shimmers, Lenis tuning, `prefers-reduced-motion`), Playwright E2E + responsive & accessibility audit, visual QA screenshots, and final cleanup.
