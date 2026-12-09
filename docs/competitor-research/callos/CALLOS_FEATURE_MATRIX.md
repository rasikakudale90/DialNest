# CallOS Feature Matrix (Mapped to DialNest SRS Requirements)

**Status Vocabulary:**
- `Observed`: Directly verified on screen during the 8 Dec 2026 live crawl.
- `Partially observed`: Present in limited form or linked without full execution.
- `Not observed`: Not seen on any visited screen (does **not** automatically mean non-existent in hidden plans/Android app).
- `Inaccessible`: Behind an unvisited flow (e.g., Android app UI, checkout/mutating modals).
- `Unverified`: Backend/architecture/SLA claims that cannot be verified from the web UI alone.

---

## 1. Platform, Organization, Onboarding & RBAC

| Capability | DialNest SRS IDs | CallOS Status | CallOS Observed Behavior |
|---|---|---|---|
| Organization setup & settings | `FR-ADM-001`, `FR-ADM-003`, `ORG-001..003` | Observed | `/Organization/Settings` (`Organization` tab): Company Name, readonly Org Code / Device Connect Code, Industry, Team Size, Website, GST Tax Id, Address, Break Time, Working Hours. |
| Self-registration & invitations | `FR-ONB-001` | Partially observed | Public `Signup - Its free` (`/Account/Register`) observed; employee onboarding uses org Device Connect Code inside Android app rather than email invitations. |
| Bulk employee CSV/Excel import | `FR-ONB-002`, `ORG-010` | Not observed | Bulk import observed only for Excluded Phone Numbers (`/ExcludedNumbers`), not employees. |
| Configurable org hierarchy & teams | `FR-ORG-001`, `ORG-008..009` | Not observed | Flat employee list under one organization; no teams, branches, or manager reporting lines observed. |
| Custom roles & granular RBAC | `FR-RBAC-001..003`, `AUTH-005..012` | Not observed | No role builder or permission matrix UI; implied binary split between web admin and Android employee app. |
| Platform Super Admin & support audit | `FR-ADM-002`, `AUTH-010..011` | Inaccessible | Not visible in customer admin portal. |
| Soft-delete / restore employees | `ORG-006..007` | Observed | `Show Trashed Employees` checkbox and `Remove` action on `/Organization/Employees`. |

---

## 2. Mobile Setup, Call Metadata & Recording Lifecycle

| Capability | DialNest SRS IDs | CallOS Status | CallOS Observed Behavior |
|---|---|---|---|
| Android compatibility & setup flow | `FR-MOB-001..002`, `AND-006..010` | Observed (Web) / Inaccessible (APK) | Public site lists 20 OEM brands / 100+ models (Android 10+); `/MobileOnboarding?embed=true` documents 5-step setup; `/Organization/Employees` shows Android OS, SDK, Brand, Model, Board, and SIM slot telemetry. |
| Explicit recording authorization & revocation | `FR-MOB-003`, `FR-GOV-004` | Not observed (Web) | Not surfaced on the web admin portal; Android permission prompt referenced in Step 1 of `/MobileOnboarding`. |
| SIM call metadata & SIM slot capture | `FR-CALL-001`, `FR-CALL-002` | Observed | `/CallLogs` captures `Call Type` (`Incoming`, `Outgoing`, `Missed`, `Rejected`, `Blocked`), `Phone Number`, `Contact`, `Employee`, `Duration`, `Source` (`SIM 1`, `WhatsApp` filter in Monthly Report), and `Device`. |
| Manual audio file import/upload | `FR-CALL-003`, `REC-001..006` | Not observed | No manual recording upload UI in web dashboard; relies on Android companion auto-sync. |
| Recording playback UI | `REC-010` | Observed | `Play recording` modal in `/CallLogs`, `/Transcribe`, and inline HTML5 `<audio>` player in Timeline Drawer & `/CallReport/{id}`. |
| Uncertain call-recording matching review | `FR-CALL-005` | Not observed | Recordings appear strictly paired to logged call IDs; no ambiguous match queue observed. |
| Cloud telephony API/webhook ingestion | `FR-CTI-001..002` | Not observed | CallOS acts as a *webhook emitter* (outbound events to external CRMs) rather than an inbound cloud-telephony ingestion hub. |
| Multi-stage recording processing states | `FR-CALL-006`, `REC-008` | Observed | Shows `Pending`, `Completed`, plus referenced `Failed` / `No Voice` in `/Transcribe`, and `Transcript ready · AI report pending` / `Recording available · not analyzed yet` in Timeline Drawer. |

---

## 3. Transcription, AI Insights & Governance

| Capability | DialNest SRS IDs | CallOS Status | CallOS Observed Behavior |
|---|---|---|---|
| Call transcription with speakers & timestamps | `FR-AI-001`, `AI-004` | Observed | Chat-bubble UI (`AGENT SAYS` vs `CUSTOMER SAYS`) with clickable timestamp jumps (`0:00`, `2:09`, etc.), search, copy, and Romanized regional language support (e.g., Marathi/Hinglish). |
| Structured AI call insights & BANT | `FR-AI-002`, `FR-AI-007`, `AI-005..006` | Observed | `/CallReport/{id}` includes overall Score (`/10`), Team/Rep 90-day benchmarks, BANT Discovery Depth, Strengths, Gaps (`LOW`/`MEDIUM` severity), Objection Handling, `Say It Better` rewrites, Closing Quality checklist, Next Steps, and Tactical/Strategic Coaching. |
| Evidence links & uncertainty disclosure | `FR-AI-002..003`, `AI-007..009` | Partially observed | Displays `Confidence: medium` badge and quotes customer objections verbatim; however, Strengths/Gaps lack clickable timestamp links back to transcript segments, and no unverified-vs-verified badge per field was observed. |
| Human transcript & AI output correction | `FR-AI-004`, `AI-010..011` | Not observed | Transcript and AI cards are read-only; no inline edit or correction history/provenance UI observed. |
| Configurable AI autonomy & approval gates | `FR-AI-005..006`, `AI-014` | Not observed | AI transcription/analysis is triggered manually via `/Transcribe` yellow button (or automatic per plan, unverified); no action autonomy matrix or CRM write approval queue observed. |
| AI model/version tracking & evaluation | `AI-012`, `AI-019..020` | Not observed | No model identifier, prompt version, or quality feedback button visible in UI. |

---

## 4. CRM, Pipelines, Follow-ups & Coaching

| Capability | DialNest SRS IDs | CallOS Status | CallOS Observed Behavior |
|---|---|---|---|
| Contacts & Leads management | `FR-CRM-001`, `CRM-001..002` | Partially observed | No standalone Contacts/Leads directory; contacts are inferred from phone numbers & device address book inside `/CallLogs`, Timeline Drawer, and `Unique Clients`. |
| Accounts / Companies entity | `FR-CRM-006`, `CRM-003` | Not observed | No company/account grouping or B2B hierarchy observed. |
| Opportunities / Deals & Pipelines | `FR-CRM-002`, `FR-CRM-007`, `CRM-004`, `CRM-010` | Partially observed | `/OpportunitiesClosed` tracks binary/status lifecycle (`Open`, `Unanswered`, `Deal Closed`, `Open Again`) + `Deal Close Count` via `Close Deal` action; no multi-stage Kanban pipeline, deal value, or close date. |
| Customer timeline | `FR-CRM-003`, `CRM-007` | Observed | Slide-over Contact Timeline Drawer in `/CallLogs` aggregates calls, AI scores, transcripts, BANT, objections, and quick `Call`/`WhatsApp` links. |
| Lead dispositions / Call Statuses | `FR-CRM-002` | Observed | `/Organization/Dispositions`: 5 customizable + 3 fixed statuses synced to mobile after-call popup and `/CallReport/{id}` Lead Status dropdown. |
| Notes & Follow-ups / Tasks | `FR-CRM-004`, `FR-CRM-008`, `CRM-008..009` | Partially observed | `LEAD STATUS`, `FOLLOW UP ON` datetime, and `NOTES` editable in `/CallReport/{id}`; visible in `/CallLogs` columns. No dedicated Tasks inbox, task status lifecycle, or reminders queue observed. |
| Duplicate detection & merge | `FR-CRM-005`, `CRM-014..015` | Not observed | Deduplicates implicitly by phone number inside `Unique Clients` / `Opportunities`; no duplicate review/merge UI. |
| Coaching scorecards & playbooks | `FR-COACH-001..002` | Partially observed | Fixed BANT AI scorecard + `/Resources` playbook ebooks; no manager-created custom scorecards or employee acknowledgement workflow observed. |

---

## 5. Analytics, Integrations, Notifications & Governance

| Capability | DialNest SRS IDs | CallOS Status | CallOS Observed Behavior |
|---|---|---|---|
| Dashboards & periodic analytics | `FR-AN-001..003`, `ANA-001..009` | Observed | `/Dashboard` (opportunities, leaderboard, charts, Today/Yesterday/Last Week cards) and `/Organization/Employees/Report` (9 tabs including Monthly Calendar Heatmap, Never Attended, Not Pickup by Client, Working vs Non-Working Hours, `.xlsx` export). |
| Missing vs zero distinction | `FR-AN-003`, `ANA-004` | Partially observed | Displays empty-state messages (`No opportunities found`) and `-` for non-connected call duration, but `Avg Talk Time` showed `0m 0s` despite non-zero talk times below it (UI bug). |
| Outbound CRM & automation webhooks | `FR-INT-002`, `FR-WF-001..002` | Observed | `/Integrations`: LeadSquared, Zoho Flow, Odoo 17+, B2B Bricks, Zapier, Pabbly, Make, Custom HMAC-SHA256 Standard Webhooks, delivery log, 3-day retry schedule. |
| Notifications | `FR-NOT-001` | Partially observed | `/Organization/Settings` (`Email Notifications` tab): daily status report emails (PDF/Excel) + mobile after-call popup toggle. No in-app notification center observed. |
| Audit log, retention & deletion | `FR-GOV-001..002`, `SEC-010`, `REC-012..014` | Not observed (Web) | Public footer has `/delete-account` and `/PrivacyPolicy`, plus ISO/GDPR badges; no in-app audit trail viewer or retention/deletion policy console observed. |
| Billing, subscriptions & invoices | Deferred in DialNest P0 | Observed | `/Subscription` (Starter ₹99/user/mo, Growth + ₹299/mo AI/storage, 5 GB packs, Razorpay UPI) and `/Invoices` (GST 18%, PDF download). |
