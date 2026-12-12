# DialNest Android Employee App — Screenshot Analysis & Phased Implementation Plan

**Date:** 2026-12-11  
**Target:** `apps/android` — Native Kotlin + Jetpack Compose + Material 3  
**Authorities:**
1. [DialNest SRS](../DialNest_SRS.md) (`AND-001..015`, recording honesty, keystore security, tenant isolation)
2. [AGENTS_DialNest.md](../../AGENTS_DialNest.md) (Engineering, security, and competitor research rules)
3. [DESIGN_TOKEN.md](../DESIGN_TOKEN.md) (Section 10 Jetpack Compose / Material 3 tokens — synced with `apps/web`)
4. [OpenAPI Contract](../../packages/contracts/openapi.json) (Backend API contract)
5. Reference Screenshots (`docs/images/*.jpeg` for CallOS mobile layout/feature reference; `docs/images/dashboard.png` & `apps/web` for DialNest UI/UX identity)

---

## 1. Deep Analysis of CallOS Android Screenshots (`docs/images/*.jpeg`)

### 1.1 Screen-by-Screen Reference Breakdown

1. **Dashboard (`dashboard.jpeg`, `dashboard1.jpeg`)**
   - **Header & Context:** Top bar with brand mark on the left, role pill badge (`Admin`) on the right, personalized greeting (`Good day, <Name>` + organization subtitle).
   - **Hero Summary Card:** Rounded dark-gradient card (`Today's Overview`) containing a **2×2 KPI sub-grid** (`Total Calls`, `Connected + %`, `Talk Time`, `Missed`).
   - **Quick Actions Strip:** 4 equal-width square/rounded-rect icon tiles (`Call logs`, `Transcribe`, `Employees`, `Analytics`).
   - **Top Opportunities (`this week`):** Ranked list card (`1`, `2`, `3` circular badges), contact/number + duration subtitle, green pill multiplier/score badge, overflow `⋮` menu.
   - **Top Salespeople (`this week`):** Ranked card with initials avatar (`PM`), name, `calls · connected` subtitle, `#1` rank pill.
   - **Recent Calls:** Card list with incoming/outgoing direction icon, contact/phone number, source tag (`SIM 1`), employee + direction + time metadata, duration on the right, overflow `⋮` menu.

2. **Call Logs (`calllogs.jpeg`, `calllogs1.jpeg`)**
   - **Top Bar:** Screen title (`Call Logs`) + search icon (`🔍`) on the right.
   - **Horizontal Filter Chip Row:** Pill dropdown chips (`Date`, `Type ▾`, `Source ▾`, `Status ▾`, `Employee ▾` when permitted).
   - **Date-Grouped List (`Today`):** Single-line-height-optimized white cards with:
     - Left circular status/action button (filled blue `▶` play button when recording audio exists; light-blue phone icon when no recording is attached).
     - Title (contact name or E.164 phone), inline source pill (`SIM 1` / in DialNest: `Manual Upload` / `Telephony` / `Imported`), subtitle (`Employee · Direction · Time`).
     - Right column: formatted duration (`1m 37s` / `0s`) + call direction indicator + overflow `⋮` menu.

3. **Transcribe / Recordings Queue (`transcribe.jpeg`)**
   - **Top Bar & Filters:** `Transcribe` title + search `🔍`; filter chips (`Status ▾`, `Employee ▾`).
   - **Processing & Action Cards:**
     - Left square/rounded play preview button (`▶`) for recordings with audio.
     - Contact/number + source badge.
     - Right-aligned status pill (`Pending` amber; in DialNest: `Queued`, `Processing`, `Ready`, `Failed`, `Needs Review`) + primary action pill (`✨ Transcribe` / `Retry` / `Review AI`) + overflow `⋮`.

4. **Employees / Team (`employees.jpeg`)**
   - **Top Bar:** `Employees` title + search `🔍`.
   - **List:** Clean white cards with initials avatar (`PM`, `RC`), name, and chevron `>` leading to employee-scoped call/activity summary (only visible when user has team/manager read permission).

5. **More / Profile Menu (`menu.jpeg`)**
   - **Profile Summary Card:** Initials avatar, full name, email, organization name, and role badge.
   - **Grouped Settings/Feature List Card:** Icon-in-soft-tile + label + optional `NEW` badge + chevron `>` (`Opportunities closed`, `Reports`, `Call status`, `Resources`, `Subscription`, `Settings`, `Help & support`).
   - **Destructive Action:** Full-width outlined red `Log out` pill button at the bottom.

6. **Bottom Navigation Bar (5 Tabs)**
   - `Dashboard` | `Call Logs` | `Transcribe` | `Employees` | `More`.

---

### 1.2 Adaptation Rules: CallOS Layout Reference → DialNest Web-App UI/UX & SRS Compliance

| Aspect | CallOS Reference | DialNest Android (`apps/android`) Target |
|---|---|---|
| **Visual Identity & Tokens** | Bright blue `#1D4ED8` / plain white | **Exact `apps/web` (`DESIGN_TOKEN.md` §10) tokens:** `#F5F5FA` app canvas, `#FFFFFF` cards with `1.dp` `#8586AF` (`26%` alpha) lavender outline, `13.dp` card radius, `7.dp` control radius, `#477F99` header/hero teal (`#3F6E8B → #386985` gradient), `#2537B9` primary action blue, `Plus Jakarta Sans` + `JetBrains Mono` (`tabular-nums`). |
| **Navigation (5 Tabs, Employee-Focused)** | Dashboard, Call Logs, Transcribe, Employees, More | **Bottom Nav (5 tabs):** `Home` (Dashboard), `CRM` (Leads/Contacts/Deals/Tasks), `Calls` (Call Logs & Recording Upload), `AI` (Transcribe / Processing Queue & Insights), `More` (Team if permitted, Analytics, Notifications, Settings, Workspace Switcher, Sign Out). |
| **Recording Honesty (`AND-006..010`)** | `SIM 1` chips & automatic SIM log assumption | **No OS-bypass SIM recording.** Honest SAF (`ActivityResultContracts.OpenDocument` / `GetContent`) audio import + WorkManager chunked/resumable upload queue (`POST /api/v1/recordings/upload-sessions`, `PUT` / signed URL, `finalize`, `match`). Calls without audio clearly show *"No recording attached"* with an *"Upload Audio"* action. |
| **RBAC & Tenant Scope (`AND-001..005`)** | Admin-heavy views | **Employee-scoped by default** via `GET /api/v1/auth/me` + `X-Organization-Id`. Manager/team views (e.g., `Employees` / `Team` in `More` or filter chips) render **only** if `permissions` allow; backend enforces all scope ceilings. |
| **AI Governance (`AGENTS_DialNest.md §5`)** | One-tap `Transcribe` | **Assistive AI with Evidence & Correction Survival:** Shows processing state (`queued`, `processing`, `completed`, `failed`), evidence-linked transcript segments & insights, confidence/uncertainty indicators, and inline human correction (`PATCH /api/v1/ai/segments/{id}/correction`, `insights/{id}/correction`) matching `apps/web`. |
| **CRM & Tasks Parity (`apps/web`)** | Only `Top opportunities` & `Opportunities closed` | Full employee CRM parity with `apps/web`: Leads (view/update/convert), Contacts (view/create/update), Deals/Opportunities (stage move), Unified Timeline, and **Tasks & Follow-ups** (`AND-002..005`). |

---

## 2. Proposed `apps/android` Module & Package Architecture

```text
apps/android/
├── gradle/libs.versions.toml          # Version catalog (Kotlin, Compose BOM, Hilt, Retrofit/OkHttp, Room, WorkManager, Media3)
├── build.gradle.kts
├── settings.gradle.kts
├── app/
│   ├── build.gradle.kts               # Env-driven BuildConfig (API_BASE_URL, SUPABASE_URL/ANON_KEY placeholders)
│   └── src/main/java/com/dialnest/app/
│       ├── DialNestApplication.kt     # Hilt + WorkManager Configuration
│       ├── MainActivity.kt            # Single-activity Compose host + deep links + session lock observer
│       └── navigation/                # Bottom nav + type-safe Compose Navigation routes
├── core/
│   ├── designsystem/                  # DESIGN_TOKEN.md §10 (Color, Type, Shape, Card, Badge, Button, Skeleton, Empty/Error)
│   ├── network/                       # OkHttp + Retrofit + Kotlinx Serialization, AuthInterceptor, X-Organization-Id, ErrorEnvelope parser, SSE client
│   ├── auth/                          # EncryptedSharedPreferences / Keystore token store, session manager, org switcher, logout/revocation wipe
│   ├── database/                      # Room DB (upload queue state, P1 selective offline cache)
│   └── model/                         # Domain DTOs aligned with packages/contracts/openapi.json
└── feature/
    ├── auth/                          # Sign-in, Dev-Auth (debug only), Workspace Switcher, Invitation Accept
    ├── dashboard/                     # Employee Home: Teal hero overview, Quick Actions, My Tasks Due, Recent Calls, Top Opportunities
    ├── crm/                           # Leads, Contacts, Deals (stage sheet), Unified Timeline, Tasks & Activity logger
    ├── calls/                         # Call Logs, Call Detail, Audio Playback (Media3), SAF Audio Import, WorkManager Upload Queue
    ├── ai/                            # Transcribe/Processing Queue, Evidence-Linked Transcript & Insights, Human Correction, Approvals (if permitted)
    └── more/                          # Profile, Notifications Inbox (SSE/polling), Team (if permitted), Analytics Summary, Settings & Sign Out
```

---

## 3. Phased Implementation Plan

### Phase A — Gradle Scaffold, Design System (`DESIGN_TOKEN.md` §10) & Core Networking
- **Deliverables:**
  - Initialize `apps/android` Gradle project (Kotlin, Jetpack Compose BOM, Material 3, Hilt, Navigation Compose, Retrofit + OkHttp + `kotlinx.serialization`, Coil, Media3 ExoPlayer, WorkManager, Security Crypto / Keystore).
  - Configure `build.gradle.kts` with environment-driven `BuildConfig` fields (`API_BASE_URL` via `local.properties` / env vars—zero hardcoded secrets or URLs).
  - Implement `core:designsystem` matching `apps/web` and `DESIGN_TOKEN.md` §10:
    - Exact colors (`AppBackground #F5F5FA`, `CardSurface #FFFFFF`, `HeaderTeal #477F99` gradient `#3F6E8B -> #386985`, `OutlineLavender #8586AF` @ `26%`, `PrimaryBlue #2537B9`, `ChartTeal #398F91`, `CopperAccent #BD7945`, `BrandGold #F5C563`, `SuccessGreen #21865B`, `DangerRed #C65353`).
    - Bundled `Plus Jakarta Sans` & `JetBrains Mono` fonts with `tnum` (tabular numerals) for durations, counts, and INR amounts.
    - Shared primitives: `DialNestCard` (`13.dp` radius, `1.dp` lavender border), `DialNestButton`, `DialNestStatusBadge`, `DialNestFilterChip`, `DialNestTextField`, `DialNestTopBar`, `DialNestEmptyState`, `DialNestErrorBanner`, `DialNestShimmer`.
  - Implement `core:network`: `ErrorEnvelope` (`code`, `message`, `request_id`, `field_errors`), `X-Organization-Id` header injection, `Authorization: Bearer` interceptor, and token refresh/401 revocation handling.
- **Verification:** `./gradlew :app:assembleDebug :core:designsystem:testDebugUnitTest :core:network:testDebugUnitTest`.

### Phase B — Authentication, Keystore Security & Workspace Context (`AND-001`, `AND-011`, `AND-012`)
- **Deliverables:**
  - `core:auth`: Android Keystore-backed `EncryptedSharedPreferences` for session tokens + active `organization_id`.
  - Sign-In screen (matching `apps/web` `/auth/sign-in` aesthetic: `#477F99` header/brand card, clean email/password or token/dev-auth in `debug` build type only).
  - `GET /api/v1/auth/me` & `GET /api/v1/organizations/mine` bootstrap + **Workspace Switcher** screen (clears all in-memory/Room tenant caches on org switch).
  - **Revocation & Logout (`AND-012`):** On `401`/`403` membership revocation or user `Log out`, immediately wipe keystore tokens, Room caches, pending WorkManager jobs, and reset backstack to Sign-In.
  - Bottom Navigation Shell (`Home`, `CRM`, `Calls`, `AI`, `More`) with permission-aware visibility.
- **Verification:** Unit tests for Keystore storage wrapper, org-switch cache clearing, and `401` forced-logout flow; UI test for Sign-In → Workspace Switcher.

### Phase C — Employee Dashboard (`Home`) & Core CRM / Tasks (`AND-002..005`)
- **Deliverables:**
  - **Dashboard (`Home`):** CallOS-inspired layout in DialNest tokens:
    - Header with DialNest mark, active workspace/role pill, greeting (`Good day, <Name>`).
    - **Teal Gradient Hero Card** (`#3F6E8B -> #386985`): 2×2 KPI sub-grid (`Total Calls`, `Connected`, `Talk Time`, `Tasks Due` / `Missed`) backed by `GET /api/v1/analytics/summary`.
    - **Quick Actions Strip:** 4 tiles (`Log Call`, `Upload Audio`, `My Tasks`, `Leads`).
    - **My Tasks Due Today** + **Top Opportunities** + **Recent Calls** cards with `⋮` quick-action bottom sheets.
  - **CRM Tab (Segmented: `Leads` | `Contacts` | `Deals` | `Tasks`):**
    - Search + filter chips matching `apps/web`.
    - Lead detail & status update / convert (`POST /api/v1/crm/leads/{id}/convert`).
    - Contact detail + unified activity timeline (`GET /api/v1/crm/records/{type}/{id}/timeline`) + log activity (`POST /api/v1/crm/activities`).
    - Deals list + stage-change bottom sheet (`POST /api/v1/crm/opportunities/{id}/stage`) with minor-unit INR formatting (`₹`).
    - Tasks list with due-date badges, priority, and one-tap completion (`PATCH /api/v1/crm/tasks/{id}`).
- **Verification:** ViewModel + Repository unit tests with MockWebServer; Compose UI tests for KPI rendering, Lead/Task list filtering, and activity logging.

### Phase D — Calls, Honest SAF Audio Import, WorkManager Upload Queue & Playback (`AND-006..010`)
- **Deliverables:**
  - **Call Logs Screen (`Calls`):**
    - Search + horizontal filter chips (`Date`, `Direction`, `Status`, `Recording`).
    - Date-grouped call cards: circular `▶` play button (when recording exists) or phone icon + *"No recording attached"* + `Upload` action (never implies recording exists when absent, `AND-010`).
    - Quick **Log Call** bottom sheet (`POST /api/v1/calls`).
  - **SAF Authorized Audio Import & Validation (`AND-006`, `AND-009`):**
    - System document picker (`audio/*` — `.wav`, `.mp3`, `.m4a`, `.ogg`, `.amr`, `.webm`) + explicit validation for unsupported MIME/extensions, empty files, and size limits with clear user messaging.
    - Explicit device-capability disclosure banner (no OS-bypass SIM recording).
  - **Resumable WorkManager Upload Queue (`AND-007`, `AND-008`):**
    - Room-backed `UploadJobEntity` keyed by `(organization_id, idempotency_key, sha256)` to prevent duplicates on retry/app kill.
    - Flow: `POST /api/v1/recordings/upload-sessions` → upload binary (supports local `PUT` and S3/Supabase pre-signed URLs) with live progress notification & UI progress bar → `POST /api/v1/recordings/{id}/finalize` → optional `match` to call.
    - Pause/Retry/Cancel controls on failed or interrupted uploads.
  - **Call Detail & Media3 Audio Player:**
    - `GET /api/v1/recordings/{id}/playback-url` streamed via ExoPlayer/Media3 with play/pause, scrubber, speed (`1x`/`1.5x`/`2x`), and duration in `JetBrains Mono`.
- **Verification:** WorkManager `TestListenableWorkerBuilder` tests for upload interruption, retry without duplicate creation, and unsupported format rejection; `MockWebServer` tests for upload-session → finalize flow.

### Phase E — AI Transcribe Queue, Evidence-Linked Insights, Human Corrections & `More` (`AND-007`, `AND-015` prep)
- **Deliverables:**
  - **AI Tab (`Transcribe` / Processing Queue):**
    - Filter chips (`Status`, `Date`) + cards showing processing lifecycle (`Queued`, `Processing`, `Completed`, `Failed`, `Needs Review`) and `Retry` (`POST /api/v1/recordings/{id}/retry`) on failed jobs.
  - **Recording AI Intelligence Screen (matching `apps/web` `/calls/[id]/intelligence`):**
    - Summary, sentiment, action items, uncertainty/confidence badges, and **evidence-linked transcript segments** (tap segment to jump Media3 audio player to timestamp!).
    - Inline **Human Correction** sheet for transcript segments (`PATCH /api/v1/ai/segments/{id}/correction`) and insights (`PATCH /api/v1/ai/insights/{id}/correction`) with `Human Corrected` badge preserved across reruns.
    - AI Approvals sub-view (`GET /api/v1/ai/approvals`, `POST /api/v1/ai/approvals/{id}/decision`) shown only if user's role has approval permission.
  - **More Tab:**
    - Profile & Workspace card (with quick `Switch Workspace` action).
    - **Notifications Inbox** (`GET /api/v1/notifications`, mark read, SSE live updates when foregrounded).
    - **Team / Employees** (permission-gated `GET /api/v1/memberships` + `GET /api/v1/teams`).
    - **My Analytics Summary**, **Device Recording Status / Help**, and **Log Out**.
- **Verification:** Unit tests for SSE event parsing, transcript timestamp jump, and correction mutation; Compose UI tests for AI queue state badges and correction survival display.

### Phase F — Verification, Accessibility, Polish & Device Matrix QA
- **Deliverables:**
  - Accessibility pass: `contentDescription` on all icon-only buttons, TalkBack traversal order, `>= 48.dp` touch targets, `fontScale` up to `1.3x` without clipping, and status badges never relying on color alone.
  - Reduced-motion support (`Settings.Global.ANIMATOR_DURATION_SCALE` check).
  - Full live integration test against local `services/api` (`10.0.2.2:8000` from Android Emulator): Sign-In → Workspace → Dashboard → Lead/Task update → Log Call → SAF Audio Upload → Playback → AI Intelligence & Correction → Logout.
  - Document tested Android API levels / emulator / physical device matrix in `docs/` (`AND-001..012` traceability).
- **Verification:** `./gradlew testDebugUnitTest connectedDebugAndroidTest lintDebug` + `progress.md` / `REPO_MEMORY.md` update.
