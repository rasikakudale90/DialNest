# CallOS UX & Interface Audit

**Audit Date:** 8 December 2026  
**Scope:** Signed-in web workspace (`https://callos.in/*`) at Desktop (`1440×900`), Tablet (`768×1024`), and Mobile (`390×844`), plus public landing page (`/`).

---

## 1. Information Architecture & Navigation

- **Shell Structure:** Fixed left sidebar (`~240px`, light `#FFFFFF` surface, single expandable `Manage` accordion, bottom user profile card + `Sign Out`) paired with a sticky top bar (`≡` toggle, `<h1>` page title, right-aligned Device Connect Code pill).
- **Strengths:**
  - Shallow navigation (flat 1–2 levels max); users reach Call Logs, Transcribe, Opportunities, Reports, and Integrations in one click.
  - Persistent top-right Device Connect Code pill reduces friction when onboarding new field reps.
  - Contextual **Contact Timeline slide-over drawer** in `/CallLogs` keeps list context intact while reviewing a prospect's full call history, audio, and AI summary.
  - Clear 3-step onboarding banner on `/Transcribe` and `Mobile Onboarding` step-by-step wizard reduce learning curve for non-technical Indian SMB teams.
- **Weaknesses:**
  - `/CallReport/{id}` opens in a new browser tab instead of supporting both quick-peek drawer and deep-link route seamlessly.
  - `Opportunities Closed` mixes pipeline opportunities with closed deals under one label, and there is no dedicated Leads/Contacts/Tasks nav item.
  - No global top search bar or organization switcher (single-org workspace assumption).

---

## 2. Dashboard Composition & Data Visualization

- **Visual Hierarchy:** Effective top-to-bottom rhythm on `/Dashboard`: Hot Opportunities → Team Leaderboard → Performance Charts → Today/Yesterday/Last Week stacked KPI cards → Tabbed Detailed Analytics.
- **Observed Visual / Data Defects:**
  - **Metric Bug (`Avg Talk Time`):** On `/Dashboard`, `Top Opportunities – This Week` displays `Avg Talk Time: 0m 0s` directly above leads with `8m 9s`, `1m 46s`, and `5m 21s` talk times.
  - **Chart X-Axis Compression:** `Daily Call Metrics` (7-day line chart) and `Call Outcome Breakdown` (stacked bar chart) render active series data clustered on the left half of the chart while leaving trailing days blank.
  - **No Global Dashboard Date Picker:** `/Dashboard` hardcodes `This Week`, `Full Month`, `Last 7 days`, `Last 30 days`, `Today/Yesterday/Last Week` per card rather than letting managers filter the dashboard uniformly.

---

## 3. Tables, Grids & Filtering Patterns

- **Observed Grid Features:** Syncfusion EJ2 DataGrids power `/CallLogs`, `/Transcribe`, `/OpportunitiesClosed`, and `/Organization/Employees/Report`, offering per-column filter icons, column chooser (`Columns`), `Reset Layout`, `Clear Filters`, global `Search`, pagination (`20` / `Show 50`), and `.xlsx` export.
- **Observed Overflow Defect:** Wide grids (`/CallLogs` 15 columns, `/Organization/Employees/Report` 21-column Employee Summary) clip rightmost columns (`Recording`, `Lead Status`, `Follow-up`, `Notes`, `Deal Status`, `Outgoing` totals) at `1440×900` without an obvious visible horizontal scroll affordance.

---

## 4. Responsive Behavior

| Viewport | Observed Behavior | Issues Found |
|---|---|---|
| **Desktop (`1440×900`)** | 2-column dashboard grid, spacious card padding (`12px` radius, subtle `#E5E7EB` borders). | Wide Syncfusion data tables clip rightmost columns horizontally. |
| **Tablet (`768×1024`)** | Dashboard cards stack cleanly into 1 column. | Left sidebar (`~240px`) stays expanded by default, squeezing content into `~500px` and wrapping topbar text onto 2 lines. |
| **Mobile (`390×844`)** | Sidebar collapses behind `≡` hamburger; KPI cards stack vertically. | Top header wraps `Call Analytics Dashboard` + `Your device connect code is` + badge into 3–4 cramped lines with bottom clipping; `Opportunities Pipeline` table overflows horizontally. |

---

## 5. Accessibility & Interactive States

- **Strengths:**
  - High-contrast text (`#0F172A` / `#1E293B` on `#FFFFFF`) and readable status pills with icons alongside colors (`Completed` checkmark, `Pending` hourglass, `Hot`/`Warm` labels).
  - Clean empty states observed on `/Integrations` (`No integrations yet` + catalog) and `/OpportunitiesClosed` → `Repeat Client` (`No opportunities found.`, `No Deal Status found`).
  - Readable two-tone chat-bubble transcript with search and clickable timestamps.
- **Weaknesses / Risks:**
  - Icon-only table action triggers (yellow transcribe button, timeline icon, handshake icon) rely heavily on small tooltips/familiarity; several header info tooltips are tiny blue `(i)` circles.
  - No visible focus-ring consistency verified across third-party Syncfusion widgets, and no keyboard-shortcut guidance for audio playback/scrubbing.
  - Runtime console errors observed during navigation: SignalR `404 Error: No Connection with that ID` and `Uncaught ReferenceError: resizeOnboardingIframe is not defined` on `/Organization/Employees`.
