# CallOS Crawl Summary

- **Crawl Date:** 8 December 2026 (18:55 UTC – 19:08 UTC / 9 December 2026 00:25 – 00:38 IST)
- **Target Product:** CallOS (`https://callos.in/`)
- **Method:** Supervised read-only browser reconnaissance via Google Chrome DevTools (signed-in customer organization workspace provided by the product owner + isolated public landing/login inspection).
- **Viewports Tested:**
  - Desktop: `1440×900` (all primary signed-in pages and public landing page)
  - Tablet: `768×1024` (`/Dashboard`)
  - Mobile: `390×844` (`/Dashboard`)

---

## 1. Access Scope & Limitations

- **Compliance Guardrails:** Strictly read-only inspection. Zero records were created, edited, or deleted; no invitations, exports, webhooks, billing changes, or sign-out actions were triggered.
- **PII Redaction Policy:** Real customer names, phone numbers, employee names, admin email, and organization device connect codes observed in the live workspace have been redacted in all repository documentation (e.g., `[REDACTED_PHONE]`, `[REDACTED_REP_1]`, `[REDACTED_CONNECT_CODE]`).
- **Inaccessible / Unverified Areas:**
  - CallOS Android companion app (`com.innovura.callos` on Google Play) was not installed or inspected on-device; mobile behavior is `Inaccessible` except where surfaced via `/MobileOnboarding?embed=true`, `/Organization/Employees` (`View Details` device telemetry), and `/Organization/Settings` (`After-call Status Popup`).
  - `/Account/Register`, `/Subscriptions/Upgrade?plan=1|2`, `/api/v1/invoices/{id}/pdf`, and third-party CRM OAuth/setup modals requiring form submission were not executed to avoid mutating account state.
  - Internal backend architecture, database schema, AI model vendor, and SLA guarantees remain `Unverified` (not inferred from UI alone).

---

## 2. Pages & Routes Visited

| Surface | Route | Status |
|---|---|---|
| Public Landing | `https://callos.in/` | Observed |
| Sign In | `https://callos.in/Account/Login` | Observed |
| Dashboard | `https://callos.in/Dashboard` | Observed |
| Employees | `https://callos.in/Organization/Employees` | Observed |
| Mobile Onboarding Guide | `https://callos.in/MobileOnboarding?embed=true` | Observed |
| Excluded Phone Number | `https://callos.in/ExcludedNumbers` | Observed |
| Call Status / Dispositions | `https://callos.in/Organization/Dispositions` | Observed |
| Call Logs (+ Contact Timeline Drawer) | `https://callos.in/CallLogs` | Observed |
| Transcribe Queue | `https://callos.in/Transcribe` | Observed |
| Transcribe Full Report / AI Audit | `https://callos.in/CallReport/{callId}?source=calllogs` | Observed |
| Opportunities Closed | `https://callos.in/OpportunitiesClosed` | Observed |
| Periodic Reports (9 tabs) | `https://callos.in/Organization/Employees/Report` | Observed |
| Integrations (3 tabs) | `https://callos.in/Integrations` | Observed |
| Resources | `https://callos.in/Resources` | Observed |
| Subscription | `https://callos.in/Subscription` | Observed |
| Invoices | `https://callos.in/Invoices` | Observed |
| Settings (5 tabs) | `https://callos.in/Organization/Settings` | Observed |

---

## 3. Overall Findings

1. **Call-First Rather Than Record-First CRM:** CallOS is not a full traditional CRM (no Accounts/Companies entity, no Kanban deal board, no multi-stage custom pipelines, no dedicated Tasks inbox). Instead, it centers around **SIM call logs synced from an Android companion app**, attaching lightweight lead status, follow-up timestamp, notes, and binary deal state (`Open` / `Deal Closed` / `Open Again` / `Unanswered`) directly to phone numbers and call logs.
2. **Standout UX Differentiators in CallOS:**
   - **Contact Timeline Slide-Over Drawer** inside `/CallLogs`: gives instant contact-level call history, total talk time, average AI score, inline audio playback, BANT summary, objections, and quick `Call`/`WhatsApp` actions without leaving the grid.
   - **Deep AI Call Audit (`/CallReport/{id}`):** Combines BANT Discovery Depth scores, Strengths/Gaps with severity pills, Objection Handling scores, **"Say It Better" side-by-side coaching rewrites** (`What Was Said` vs `Try Instead`), Closing Quality checklist, Tactical/Strategic coaching, and **Romanized Indian-language chat-bubble transcripts** (observed Marathi/Hinglish) with clickable timestamp audio jumps.
   - **Standard Webhooks Developer Experience (`/Integrations`):** Built-in HMAC-SHA256 webhook spec, live payload sample loader from the user's latest call, delivery logs, and pre-built CRM connectors (LeadSquared, Zoho Flow, Odoo 17+, Zapier, Pabbly, Make).
   - **Periodic Reports & Monthly Calendar Heatmap (`/Organization/Employees/Report`):** Rich time-of-day, day-of-week, never-attended, not-pickup-by-client, and employee-by-day-of-month matrix with working-hours vs non-working-hours breakdown.
3. **Key Gaps & Defects Where DialNest Must Differ or Improve:**
   - **No Universal CRM Entities / Pipelines / Tasks:** DialNest P0 requires full Leads, Contacts, Accounts/Companies, Deals/Opportunities with configurable multi-stage pipelines, duplicate merge review, and dedicated Tasks/Follow-ups.
   - **AI Governance & Human Correction Gaps:** CallOS has no inline transcript editing/correction provenance, no explicit distinction between verified human facts vs AI guesses, no configurable AI autonomy/approval gates, and limited per-claim evidence jumping outside Objection Handling.
   - **Multi-Tenancy, RBAC & Privacy Gaps:** CallOS exposes only a simple Admin web portal + Mobile Employee split—no custom roles, team hierarchy scoping, audit trail viewer, or data retention/deletion policy UI was observed.
   - **Observed UI/Responsive Defects:** Horizontal table clipping at `1440px`, uncollapsed sidebar squeezing tablet (`768px`) views, cramped mobile (`390px`) top header with device connect code, `0m 0s` Avg Talk Time display bug on Dashboard, x-axis chart compression, and console errors (`SignalR 404` / `resizeOnboardingIframe` undefined).
