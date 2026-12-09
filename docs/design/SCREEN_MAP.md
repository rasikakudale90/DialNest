# DialNest Screen & Route Map

> **STATUS: REFERENCE ONLY — FRONTEND DEFERRED (Owner Override — 9 Dec 2026)**  
> Per explicit product-owner instruction, **UI/UX designs and frontend implementation will begin only after the backend is 100% complete**, using UI/UX designs supplied by the product owner. Use this map solely to ensure backend APIs cover all required product capabilities.

**Baseline Authority:** [DialNest SRS v2.1 §6.1–6.2](../../DialNest_SRS.md) & [CallOS Page Inventory](../competitor-research/callos/CALLOS_PAGE_INVENTORY.md).  
**Framework:** Next.js App Router + TypeScript + Tailwind CSS.  
**Route Isolation Rule:** Public, authenticated onboarding, organization-scoped (`(org)`), and restricted internal platform-admin (`(platform-admin)`) routes live in distinct App Router route groups. UI route guards never substitute for server-side authorization.

---

## 1. Public & Auth Entry Route Group `(public)`

| DialNest Route | Primary Roles | Purpose & Core Modules | CallOS Reference | SRS Mapping |
|---|---|---|---|---|
| `/` | Public | DialNest India-first landing page (positioning, honest Android recording compatibility overview, privacy/consent stance) | `https://callos.in/` | `NFR-009`, `FR-CALL-002` |
| `/auth/sign-in` | Unauthenticated | Identity-provider sign-in | `/Account/Login` | `AUTH-001`, `FR-ONB-001` |
| `/auth/sign-up` | Self-registering owner | Organization self-registration & verification | `/Account/Register` | `FR-ONB-001`, `US-002` |
| `/auth/invite/[token]` | Invited user | Invitation validation, role/scope preview, acceptance into specific tenant | — (DialNest P0) | `FR-ONB-001`, `US-002` |
| `/privacy`, `/terms` | Public | Privacy disclosures and terms placeholders (pending legal review) | `/PrivacyPolicy`, `/TermsOfService` | `FR-GOV-005` |

---

## 2. Workspace Selection & Onboarding Route Group `(auth)`

| DialNest Route | Primary Roles | Purpose & Core Modules | CallOS Reference | SRS Mapping |
|---|---|---|---|---|
| `/workspaces` | Multi-org member | Active organization switcher (clears client caches/SSE on switch) & create-organization flow | — (DialNest P0) | `AUTH-003`, `TEN-002`, `WEB-002` |
| `/onboarding/setup` | Org Owner / Admin | First-run org setup: locale/timezone, team/hierarchy defaults, pipeline defaults, AI autonomy posture, retention notice | `/Organization/Settings` | `FR-ADM-003`, `Journey A` |

---

## 3. Organization-Scoped Workspace `(org)` (`/app/[orgSlug]/...` or active-org context)

*Active organization badge and switcher are always visible in the top header. Every route below filters nav items and actions by effective RBAC permissions.*

| DialNest Route | Permitted Roles | Purpose & Core Modules | CallOS Reference | SRS Mapping |
|---|---|---|---|---|
| `/dashboard` | Owner, Admin, Manager, Analyst, Employee (scoped) | Role-scoped overview: Hot Leads/Opportunities, Pipeline summary, Team Leaderboard, Call Performance charts, Period cards (with global date-range + team filter + unavailable-vs-zero indicators) | `/Dashboard` | `FR-AN-001`, `FR-AN-003`, `ANA-001..006` |
| `/crm/leads` | Employee, Manager, Admin | Leads list + filter/search/bulk-assign + duplicate warning badge + create/import modal | — (DialNest P0; CallOS only via CallLogs) | `FR-CRM-001..002`, `FR-CRM-005` |
| `/crm/contacts` | Employee, Manager, Admin | Contacts directory, search, duplicate merge review queue | — (DialNest P0) | `FR-CRM-001`, `FR-CRM-005` |
| `/crm/accounts` | Employee, Manager, Admin | Accounts / Companies directory linking multiple contacts, leads, and deals | — (DialNest P0) | `FR-CRM-006`, `CRM-003` |
| `/crm/deals` | Employee, Manager, Admin | Deals / Opportunities with toggleable **Kanban Pipeline Board** & **Table View**, configurable stages, `Close Deal` / stage history | `/OpportunitiesClosed` | `FR-CRM-002`, `FR-CRM-007`, `CRM-004` |
| `/crm/records/[type]/[id]` | Scoped Owner / Manager | Unified customer/deal detail page: profile, linked accounts/contacts, chronological timeline (calls, notes, stage changes, tasks), follow-ups | Contact Timeline Drawer | `FR-CRM-003`, `FR-CRM-008` |
| `/tasks` | Employee, Manager | Dedicated Tasks & Follow-ups workspace (My Tasks, Overdue, Team Tasks, AI-suggested tasks pending acceptance) | — (CallOS lacked dedicated view) | `FR-CRM-004`, `US-015` |
| `/calls` | Employee, Manager, Analyst | Call Logs table (responsive scroll + column chooser + search/filters), SIM/source/device context, **Contact Timeline Slide-Over Drawer**, manual **Upload Recording** trigger | `/CallLogs` | `FR-CALL-001..006`, `PROPOSED-CRM-009` |
| `/calls/recordings/queue` | Employee, Manager, Admin | Recording upload, validation, duplicate detection, uncertain call-to-recording match review, and AI processing queue (`Pending`, `Processing`, `Awaiting Review`, `Failed` with retry) | `/Transcribe` | `FR-CALL-004..006`, `REC-001..014` |
| `/calls/[callId]/intelligence` | Scoped Employee, Manager | Full AI Call Intelligence & Evidence Audit: synced audio player, editable chat-bubble transcript with correction provenance, evidence-linked summary/insights, uncertainty badges, BANT/coaching cards (P1), Lead & Follow-up panel | `/CallReport/{callId}` | `FR-AI-001..004`, `FR-AI-007` |
| `/ai/approvals` | Authorized Reviewer, Manager, Admin | AI Autonomy Review Queue: approve, edit, or reject AI-proposed CRM updates, tasks, or drafted external actions before execution | — (DialNest P0) | `FR-AI-005..006`, `US-013`, `US-024` |
| `/analytics` | Manager, Owner, Analyst | Multi-tab analytics (`Summary`, `Trends`, `Day-wise`, `Hourly`, `Monthly Heatmap`, `Unanswered/Unattended`, `Processing Health`), clear metric definitions/freshness, permission-gated CSV/Excel export | `/Organization/Employees/Report` | `FR-AN-001..003`, `PROPOSED-AN-004` |
| `/coaching` *(P1)* | Manager, Employee | Configurable scorecards, manager call evaluations, employee feedback & acknowledgement | `/CallReport` + `/Resources` | `FR-COACH-001..002` |
| `/notifications` | All Org Members | In-app notification inbox (assignments, overdue tasks, processing results, AI approvals, revoked permissions) + preferences | `/Organization/Settings` (Email tab only) | `FR-NOT-001`, `US-019` |
| `/settings/organization` | Owner, Admin | Org identity, India-first locale/timezone, working hours/days, dispositions/call statuses, pipeline/custom field config | `/Organization/Settings` + `/Dispositions` | `FR-ADM-003`, `FR-CRM-002` |
| `/settings/team` | Owner, Admin | Team/branch/reporting hierarchy builder, employee list, invitations, CSV/Excel bulk onboarding preview, Android device diagnostics, deactivated users | `/Organization/Employees` | `FR-ONB-002`, `FR-ORG-001` |
| `/settings/roles` | Owner, Custom-Role Admin | Predefined & custom RBAC role builder with explicit permission domains, scope limits (`Self`, `Team`, `Hierarchy`, `Org`), and escalation prevention | — (DialNest P0) | `FR-RBAC-001..003`, `US-005` |
| `/settings/ai-policy` | Owner, Admin | Action-class AI autonomy matrix, confidence thresholds, model enable/disable controls | — (DialNest P0) | `FR-AI-005..006`, `SRS §11.4` |
| `/settings/integrations` | Admin | Pilot-gated cloud telephony connectors (when enabled) + P1 outbound webhook connections, delivery log, developer docs | `/Integrations` | `FR-CTI-001..002`, `FR-INT-001..002` |
| `/settings/governance` | Privacy Admin, Owner | Audit trail viewer, retention rules, legal holds, recording/data deletion requests & completion evidence, excluded numbers (`P1`) | `/ExcludedNumbers` (partial) | `FR-GOV-001..005`, `US-020`, `US-023` |

---

## 4. Restricted Platform Super Admin Route Group `(platform-admin)`

*Strictly isolated from tenant navigation; requires elevated platform operator credentials, reason-coded & time-bounded support grants, and produces immutable audit logs.*

| DialNest Route | Permitted Roles | Purpose & Core Modules | CallOS Reference | SRS Mapping |
|---|---|---|---|---|
| `/admin/tenants` | Platform Super Admin | Tenant lifecycle management (`Active`, `Suspended`, `Pending`), capacity & free-tier safeguards, tenant usage/AI metering (no routine content access) | Inaccessible | `FR-ADM-001..002`, `FR-OPS-001..004` |
| `/admin/operations` | Platform Super Admin | Queue depth, stuck/failed/dead-letter recording & AI jobs, provider health, alert status | Inaccessible | `OPS-001..010`, `SRS §17.3` |
| `/admin/support-access` | Platform Super Admin | Request/approve time-limited, reason-coded exceptional support access + audit log | Inaccessible | `FR-ADM-002`, `AUTH-011` |
