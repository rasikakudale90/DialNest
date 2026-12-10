# DialNest Frontend Gap Analysis & Redo Implementation Plan

**Date:** 2026-12-10  
**Trigger:** Product Owner audit against `DialNest_SRS.md`, `DialNest_FRONTEND.md`, `DESIGN_TOKEN.md`, `docs/competitor-research/callos/*`, `docs/design/SCREEN_MAP.md`, and `docs/design/COMPONENT_INVENTORY.md`.

---

## 1. Honest Audit: What Pass 1 Missed

1. **Authentication UX (`/auth/sign-in`):**
   - Pass 1 fell back to a raw "Paste JWT Bearer Token" textarea when Supabase env vars were absent, creating poor local-testing UX.
   - **Fix:** Keep Supabase Email + Password for staging/production, and add a local-dev-only **Email + Full Name** sign-in form backed by `/api/dev-auth` (active *only* when `LOCAL_DEV_AUTH=true` in local dev/E2E runners; never enabled in production).
2. **Public Landing & Legal Pages (`/`, `/privacy`, `/terms`):**
   - Pass 1 `/` was a bare 3-card stub. CallOS `/` and `SCREEN_MAP.md` specify a complete India-first B2B landing page with top navigation, hero positioning, honest Android compatibility/recording stance, privacy/consent highlights, and clear Sign In / Workspace CTAs.
3. **Owner Dashboard (`/dashboard`):**
   - Pass 1 had only 4 KPIs and 1 bar list. CallOS `/Dashboard` + `DESIGN_TOKEN.md` require: global date-range filter, SVG area/bar Call Performance chart using `--dn-color-primary` (`#2537B9`) + `--dn-color-chart-teal` (`#398F91`) with translucent `dn-chart-area` fill, Today/Yesterday/Last Week summary strip, Pipeline & Hot Opportunities, and Team/Tasks rail.
4. **Calls & Contact Timeline Slide-Over Drawer (`/calls`, `/calls/recordings/queue`, `/calls/[id]`):**
   - Pass 1 lacked the signature CallOS **Contact Timeline Slide-Over Drawer** (`SlideOverDrawer`) inside `/calls`, the dedicated **Transcribe / Recordings Queue** (`/calls/recordings/queue`) with 3-step onboarding banner and `Resolve Match`, and the **two-speaker chat-bubble transcript** (`Agent` left vs `Customer` right) with clickable timestamps synced to `<audio>` playback and `RecordingUploadDropzone`.
5. **Dedicated Settings & Governance Sub-Routes (`/settings/roles`, `/settings/ai-policy`, `/settings/integrations`, `/settings/governance`):**
   - Pass 1 combined everything into `/settings/organization`. `SCREEN_MAP.md` and `COMPONENT_INVENTORY.md` specify dedicated routes including `RbacPermissionMatrix` (`POST /api/v1/roles`), AI Autonomy Policy matrix, Integrations + Developers HMAC-SHA256 spec, and Governance + **Excluded Phone Numbers** (`/api/v1/crm/excluded-numbers`) + Legal Hold controls.
6. **Topbar Device Connect Code & Shell Polish:**
   - Topbar should display the active organization's `device_connect_code` pill cleanly (without clipping on mobile) alongside the Organization Switcher, Notification Bell, and User Profile.

---

## 2. Redo Execution Phases

- **Redo Phase 1:** Local dev Email/Name auth (`/api/dev-auth` + `/auth/sign-in`), `SlideOverDrawer`, `SvgAreaChart`, `Topbar` Device Connect Code pill, and updated `Sidebar` navigation.
- **Redo Phase 2:** Full Public Landing (`/`, `/privacy`, `/terms`) + SaaSlu-density `/dashboard` with global date filter, SVG Call & Pipeline charts, Today/Yesterday/Last Week strip, Hot Opportunities, and Tasks rail.
- **Redo Phase 3:** `/calls` + `ContactTimelineDrawer` + `RecordingUploadDropzone`, `/calls/recordings/queue` (3-step guide + retry + match), and `/calls/[id]` / `/calls/[id]/intelligence` (two-speaker chat bubbles, audio timestamp sync, inline correction, evidence-linked insights).
- **Redo Phase 4:** Dedicated `/crm/leads/[id]`, `/crm/contacts/[id]`, `/crm/accounts/[id]`, enhanced `/analytics`, and dedicated `/settings/roles` (`RbacPermissionMatrix`), `/settings/ai-policy`, `/settings/integrations` (with Developers HMAC spec), and `/settings/governance` (Audit + Retention + Legal Hold + Excluded Numbers).
- **Redo Phase 5:** Full `tsc --noEmit`, `next lint`, `vitest`, `next build`, Playwright E2E across all new flows, commit & push, and restart `start_local_dev.py` with `LOCAL_DEV_AUTH=true`.
