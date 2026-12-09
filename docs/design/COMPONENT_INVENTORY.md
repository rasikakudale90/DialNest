# DialNest Web Component Inventory

> **STATUS: ON HOLD / PROVISIONAL ONLY (Owner Override — 9 Dec 2026)**  
> Per explicit product-owner instruction, **UI/UX designs and frontend implementation are deferred until the backend is completely built.** The product owner will provide the final UI/UX designs before frontend work begins. Do **not** build frontend UI components from this draft without owner approval.

**Scope:** Accessible, Tailwind-styled, project-owned UI primitives (`packages/ui` / `apps/web/src/components`) and domain composites (`apps/web/src/features/*`).  
**Baseline Rules:** Every interactive element MUST support keyboard navigation, visible focus (`--dn-focus-ring`), ARIA labels, and explicit `loading`, `empty`, `error`, `disabled`, and `permission-denied` states.

---

## 1. Core UI Primitives

| Component | Variants & Props | Required States | Accessibility & Responsive Rules |
|---|---|---|---|
| `Button` | `primary`, `secondary`, `ghost`, `danger`, `icon`; sizes `sm`/`md`/`lg` | `default`, `hover`, `focus-visible`, `loading` (spinner + `aria-busy`), `disabled` | Minimum `40px` touch target on mobile; icon-only buttons require `aria-label` + tooltip. |
| `Badge / StatusPill` | `success`, `warning`, `danger`, `info`, `neutral`, `unavailable` | Static / dismissible | Must render an icon or explicit text label alongside color (`NFR-008`). Dedicated `Unavailable` style prevents mistaking missing data for `0`. |
| `Input / Select / DateTimePicker` | Text, phone (India `+91` helper), search, multi-select, date-range | `default`, `focus`, `error` (inline message), `disabled`, `readonly` | Explicit `<label htmlFor>`, `aria-invalid`, `aria-describedby` for error text. |
| `DataTable` | Sortable headers, column visibility toggle, density toggle, sticky first/last column, pagination bar | `loading` (skeleton rows), `empty`, `error` (retry), `partial` | **Fixes CallOS overflow defect:** wraps wide tables in an explicit horizontal scroll container with scroll-shadow indicators and sticky `Action` column. |
| `SlideOverDrawer` | `md` (`480px`), `lg` (`640px`) | `open`, `closing`, `loading` | Focus trap, `Escape` to close, restores focus to trigger row; full-width on `< 640px` mobile. |
| `ModalDialog` | Standard form modal, `ConfirmDestructiveDialog` (requires explicit confirm) | `open`, `submitting`, `error` | `role="dialog"`, `aria-modal="true"`, focus trap, prevents accidental backdrop close during mutation. |
| `Tabs` | Horizontal underline / pill tabs | `active`, `disabled`, `count badge` | `role="tablist"`, arrow-key navigation, scrollable tab strip on narrow screens. |
| `Card / KpiTile` | Standard card, metric tile with freshness & scope tooltip | `loading` (skeleton), `unavailable`, `error` | Tabular numerals (`tabular-nums`); scope/definition popover accessible via keyboard. |
| `StateBoundary` | `EmptyState` (icon + message + permitted CTA), `ErrorState` (safe message + correlation ID + retry), `PermissionDeniedState` | Explicit per state | Never mimics fake success or exposes raw stack traces. |
| `Toast / AlertBanner` | `info`, `success`, `warning`, `error` | Auto-dismiss / persistent | `aria-live="polite"` (or `assertive` for errors). |

---

## 2. DialNest Domain Composites (Informed by CallOS + SRS Requirements)

| Composite Component | Owning Feature | Key Capabilities & Safeguards |
|---|---|---|
| `OrgContextHeader` | Shell / Tenancy | Displays active organization name, switcher dropdown (clears client cache & SSE on switch), user role badge, notification bell, and responsive layout that never clips on mobile. |
| `ContactTimelineDrawer` | Calls / CRM | Adapted from CallOS Timeline Drawer: contact summary, 4 KPI tiles, filter pills (`All`, `Connected`, `Not connected`, `AI reports`), chronological accordions, inline audio player, quick follow-up/task action, and uncertain-match warning banner when applicable. |
| `AudioPlayerWithTranscriptSync` | Recordings / AI | Custom accessible player (play/pause, seek, playback speed `1x/1.25x/1.5x/2x`, duration) synced to clickable transcript timestamps; uses short-lived signed URLs fetched on demand and displays expiry/retry state cleanly. |
| `TranscriptViewerEditor` | AI Intelligence | Two-speaker chat bubbles (`Agent` vs `Customer`), timestamp chips, transcript search, copy, **plus DialNest inline edit/speaker-correction mode** preserving original AI output and showing `Edited by [User] at [Time]` provenance badge. |
| `EvidenceLinkedInsightCard` | AI Intelligence | Renders AI summary, BANT/discovery fields, objections, `Say It Better` rewrites, or suggested tasks with: (1) **Source badge** (`AI Extracted`, `AI Inferred`, `Human Verified`), (2) **Confidence / Uncertainty cue** (`Needs Review` when below org threshold), and (3) **Click-to-jump evidence link** scrolling the transcript to the exact timestamp. |
| `AiApprovalQueueList` | AI Governance | Lists pending AI-proposed CRM field updates, follow-up tasks, or external drafts with `Approve`, `Edit & Approve`, and `Reject` actions (`FR-AI-006`). |
| `RecordingUploadDropzone` | Recordings | P0 manual import flow: file type/size validation, progress bar, idempotent resume/retry on network drop, duplicate-file detection link, and explicit call/CRM association picker (`FR-CALL-003..005`). |
| `KanbanPipelineBoard` | CRM Deals | Drag-and-drop / accessible keyboard stage mover across configurable org pipeline stages, stage-transition validation, and list-view toggle. |
| `CallAnalyticsHeatmap` | Analytics | Employee × Day-of-Month matrix with metric selector, `Unavailable` vs `0` visual distinction, and drill-down into filtered call logs. |
| `RbacPermissionMatrix` | Roles & Permissions | Grouped capability checkboxes (`CRM`, `Recordings`, `AI Review`, `Exports`, `Governance`) + scope selector (`Self`, `Team`, `Hierarchy`, `Org`) enforcing creator permission ceiling (`FR-RBAC-002`). |
