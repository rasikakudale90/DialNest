# DialNest — FRONTEND.md
**Version:** 1.0  
**Status:** Frontend implementation blueprint  
**Primary implementation agent:** Google Antigravity  
**Current delivery target:** Business-owner / administrator web application  
**Future delivery target:** Native Android employee application  
**Product:** DialNest — Multi-tenant CRM and AI Call Intelligence Platform

> **Purpose:** This document tells Antigravity how to plan, design, implement, test and polish the DialNest frontend. It is used together with the latest approved SRS, `AGENTS.md`, and `DESIGN_TOKEN.md`. It is not a replacement for any of them.

---

# 1. Product and application boundary

DialNest has two distinct client applications:

1. **Web application — business owners, administrators, managers and supervisors.** This is the first implementation target. It is the management and operational workspace.
2. **Native Android application — employees.** This will be implemented after the web application foundation and priority workflows are stable. It is a separate native client, not a responsive web page wrapped in an Android shell.

Both clients use the **same backend API, business logic and shared database**. They do not have separate business databases. The backend remains the authority for authentication, tenant context, authorization, validation, data persistence and business rules.

## 1.1 Current scope: web application first

Antigravity MUST focus on the web application now. Do not start implementing the native Android application as part of the current frontend phase unless the owner explicitly changes the sequence.

The web application must be:
- A real, data-connected application, not a static dashboard mock-up.
- Responsive across desktop, tablet and narrow screens.
- Built for the business owner's operational needs.
- Permission-aware for owners, admins, managers and supervisors.
- Consistent with the approved SaaSlu-inspired DialNest design system.
- Structured so future Android clients can reuse API contracts and domain semantics without reusing web UI components.

## 1.2 Future Android visual continuity

The Android employee app must later share the same:
- Brand palette and semantic colour roles.
- Typography direction and hierarchy.
- Surface, outline, radius and icon style.
- Status colour meanings.
- Interaction personality and motion restraint.

However, Android must use native mobile information architecture, touch targets, navigation and platform conventions. Do not force the desktop sidebar, multi-column dashboard or hover-only interactions onto Android.

The web animation libraries specified in this document are **web-only**. Native Android should use suitable native animation APIs/libraries selected and approved during its implementation phase. Do not attempt to bundle Lenis, GSAP or Three.js into the Android application.

---

# 2. Mandatory source-of-truth hierarchy

Before writing frontend code, read these files in full:

1. Latest approved `DialNest_SRS_v2.1_One_Shot_Antigravity.md` (or the newer approved SRS if one exists).
2. `AGENTS.md`.
3. `DESIGN_TOKEN.md`.
4. Competitor research and design evidence under `docs/competitor-research/` and `docs/design/`, if the CallOS crawl has been completed.
5. Existing repository code, API contracts, OpenAPI documents, tests, migrations and implementation decisions.

Rules:
- SRS governs product behavior and scope.
- `AGENTS.md` governs engineering, security and agent conduct.
- `DESIGN_TOKEN.md` governs the visual design language and design tokens.
- This document governs frontend architecture, screen implementation, interactions, motion, responsive behavior and frontend quality.
- Existing working repository behavior must be inspected and preserved.
- If these sources conflict, document the conflict and ask the owner. Never silently choose.
- Do not invent backend endpoints, response fields, permissions, workflows or product capabilities.

---

# 3. Approved web technology baseline

| Area | Requirement |
|---|---|
| Framework | Next.js |
| Routing | Next.js App Router for new routes, unless the repository audit justifies an existing alternative |
| Language | TypeScript with strict type checking |
| Styling | Tailwind CSS |
| Design tokens | Central CSS variables mapped to Tailwind utilities as appropriate for the installed version |
| Motion | Lenis + GSAP, with optional Three.js where a real 3D scene is justified |
| API communication | Typed API client using the backend's actual contracts |
| Forms | Accessible, validated forms using the repository's established/formally approved approach |
| Charts | Accessible chart components driven by real authorized API data |
| Testing | Unit/component, accessibility, integration and browser E2E tests |

Do not add a new state library, component library, animation package, charting library, icon package or other major dependency without first checking the existing repository and documenting why it is needed. Record package purpose, bundle impact, licence, maintenance status and alternatives.

Do not assume a backend framework or provider from a previous proposal. Inspect the SRS decision register and repository before integrating.

---

# 4. Design direction — strict visual fidelity

## 4.1 Core goal

The frontend must look like a carefully designed, mature B2B SaaS product—not a generic AI-generated admin template.

Use `DESIGN_TOKEN.md` as the visual source of truth. Reproduce the SaaSlu reference's visual language closely while keeping DialNest's own brand identity and actual product workflows.

Mandatory characteristics:
- Pale cool lavender-grey workspace.
- White cards and content surfaces.
- Fine muted-lavender card outlines; this is a defining detail and MUST NOT be removed.
- Muted blue/teal sidebar with compact icon-and-label navigation.
- Deep navy / blue-grey typography.
- Restrained vivid-blue and copper accents.
- Compact, information-dense dashboard composition.
- Clear alignment, measured whitespace and consistent card geometry.
- Subtle shadows; borders remain the primary card separator.
- Restrained, purposeful chart colours and fills.
- Consistent icon weight, size, alignment and interaction feedback.

## 4.2 Explicitly prohibited visual shortcuts

Do NOT:
- Apply generic purple/blue gradients to every card, button or page.
- Use glassmorphism, neon glows, glowing borders or decorative blurred blobs as a default style.
- Create random colour cards for every KPI.
- Use oversized headings and excessive empty space that make the dashboard less useful.
- Use emoji as a replacement for a coherent icon system.
- Mix unrelated icon libraries or stroke weights.
- Use a different radius, shadow or spacing value on every component.
- copy the SaaSlu logo, name, proprietary assets or exact branded copy.
- turn every page into the same grid of four KPI cards.
- create fake metrics, fake chart values, fake users or fake call records in production.
- add decorative motion that competes with operational information.

The desired result is a DialNest product with the same visual character and quality—not a branded screenshot clone.

## 4.3 Colour and token enforcement

- Import and use the tokens from `DESIGN_TOKEN.md`.
- Preserve all eight published palette hex values exactly.
- Preserve the screenshot-sampled `#BEBED9` as a distinct sampled value; do not confuse it with published `#8586AF`.
- Keep the fine muted-lavender outline treatment on cards, panels and relevant containers.
- Do not scatter raw hex values through page components.
- Do not invent exact original font or gradient provenance. Use documented approximations until source CSS/assets verify them.
- All new colours must be added to the token system with a semantic role and contrast check.
- Use colour to communicate hierarchy, state and data meaning, not decoration.

---

# 5. Frontend architecture and code organization

Follow the repository's existing structure where it is sound. If greenfield, align with the SRS repository structure and use feature-oriented organization.

Recommended web application boundaries:

```text
apps/
  web/
    src/
      app/
        (public)/
        (auth)/
        (workspace)/
        (platform-admin)/
        api/                 # only if approved Next.js route handlers are needed
      components/
        ui/                  # accessible primitives
        layout/              # shell, sidebar, header, breadcrumbs
        data-display/        # tables, charts, metrics, timelines
        feedback/            # toast, alert, skeleton, empty/error states
      features/
        auth/
        organizations/
        dashboard/
        crm/
        pipeline/
        calls/
        intelligence/
        tasks/
        team/
        analytics/
        settings/
        audit/
      hooks/
      lib/
        api/
        auth/
        permissions/
        formatting/
        validation/
      styles/
        globals.css
        tokens.css
      types/
      tests/
```

This is a logical guide, not permission to destructively restructure an existing repository.

## 5.1 Architecture rules

- Separate route composition, feature components, shared UI primitives, API access and domain types.
- Keep page components small and compositional.
- Avoid giant components that contain data fetching, permission logic, form state and all visual markup.
- Avoid duplicated business logic in web components. Business rules belong in the backend.
- Use server components for server-side data loading when appropriate.
- Use client components only for genuine browser interaction, local interactive state or browser-only APIs.
- Avoid unnecessary client-side rendering of entire routes.
- Use a shared typed API client; do not call `fetch` ad hoc from every component.
- Keep API DTOs separate from presentation models where transformation is needed.
- Do not create frontend-only mock APIs that accidentally become production data sources.
- Keep reusable components generic, but do not over-engineer abstractions before repeated use exists.

## 5.2 Route groups and security boundaries

Separate public, authenticated, tenant/organization-scoped and restricted platform-admin routes.

Route guards are a UX convenience only. The backend MUST enforce every permission and tenant boundary. Never assume a hidden navigation item or disabled button protects data.

The active organization must be resolved from authenticated server-side context. Never trust a tenant ID supplied by a URL, local storage or client state without backend membership and permission validation.

Clear tenant-scoped client caches and local state on:
- Logout.
- Organization switch.
- Membership revocation.
- Permission refresh or role change.
- Session expiry.

Never leak privileged keys into browser bundles, HTML, serialized props or `NEXT_PUBLIC_*` variables.

---

# 6. Web application information architecture

Reconcile the following screen map with the SRS, actual backend API contracts, approved permissions and any completed CallOS research. This is a planning map, not permission to invent unsupported backend functionality.

## 6.1 Public and authentication flows

- Sign in.
- Invitation acceptance.
- Password/session recovery where supported by the selected identity provider.
- Organization onboarding and setup where specified.
- Organization switcher for users with multiple memberships.
- Session expiry and re-authentication handling.

## 6.2 Authenticated business workspace

### A. Overview dashboard
- Organization-level summary for the current user's authorized scope.
- KPI cards using real metric definitions and API data.
- Lead/pipeline summary.
- Recent CRM activity.
- Call activity and processing status where available.
- Team activity/performance where permitted.
- Follow-up/task summary.
- Recent operational events and actionable exceptions.
- Loading, partial failure, empty and permission-limited states.

Do not show a KPI unless its meaning, time window, tenant scope and source are defined.

### B. CRM
- Leads list, filters, search, sort, pagination and detail.
- Contacts list and detail.
- Accounts/companies/customer records where represented by the backend.
- Create/edit flows according to permissions.
- Ownership, assignment and permitted team visibility.
- Related activities and timeline.
- Notes and linked records only where supported.
- Confirmation and audit behavior for destructive or ownership-changing actions.

### C. Pipeline and opportunities
- Pipeline overview.
- Stage columns or stage-based list.
- Opportunity/deal cards or rows.
- Stage transitions according to backend rules.
- Deal value and relevant metadata.
- Filters and time ranges.
- Stage history and conversion metrics where supported.
- Avoid drag-and-drop unless backend transition semantics, optimistic rollback and keyboard-accessible alternatives are implemented.

### D. Calls and recordings
- Call list with available metadata and status.
- Filters and search.
- Recording availability/source indicator.
- Upload/ingestion status and processing lifecycle.
- Call detail page.
- Playback only when the backend provides an authorized playable asset and permission.
- Transcript with timestamps/segments when available.
- Retry/error states and recovery guidance.
- Clear distinction between call metadata, uploaded audio, transcript and derived AI outputs.

Never imply that every Android SIM call is automatically recorded. The UI must explain unavailable or unsupported recording sources accurately.

### E. AI call intelligence
- AI summary.
- Key points and follow-up suggestions.
- Evidence references linked to transcript segments/timestamps where available.
- Confidence/uncertainty and processing status.
- Review/correction controls according to permissions.
- Clear provenance: AI-generated vs. user-verified information.
- Human approval before consequential CRM updates or external communications where required.

Never fabricate transcript text, call facts, sentiment, coaching feedback or recommendations. Never silently overwrite verified CRM facts.

### F. Tasks and follow-ups
- Task list and detail.
- Assigned user, due date, status, priority and related CRM record.
- Filters, sorting and pagination.
- Completion and reassignment actions according to permissions.
- Overdue and upcoming views.
- Clear empty and failure states.

### G. Team and organization management
- Team/member directory.
- Invitations and membership lifecycle where supported.
- Team hierarchy and manager scope.
- Roles and permission management according to actual SRS/backend support.
- User detail and status.
- Organization settings.
- Keep DialNest platform Super Admin tools completely separate from tenant admin navigation and authorization.

### H. Analytics and reports
- Date range and filter controls.
- Lead/pipeline metrics.
- Call volume and processing metrics.
- Team metrics within authorized scope.
- Drill-down to underlying records where permission allows.
- Clear metric definitions, timezone and aggregation window.
- Export only where explicitly supported and authorized.
- Show no-data and insufficient-data states honestly.

### I. Settings, integrations and governance
- Organization settings.
- Integration/provider configuration where supported.
- Notification preferences where supported.
- Data governance, retention and audit views according to permission.
- User/profile/session settings.
- Explicit pending/failed integration states.

---

# 7. Shared application shell

## 7.1 Desktop shell

Use the reference's compact CRM dashboard structure:
- Left vertical navigation sidebar.
- Top header with page context, search where available, utility controls and profile/organization context.
- Main workspace with consistent page padding.
- Card-based content layout.
- Optional right-side information rail only when it adds real value to that page.
- Responsive collapse behavior for narrower screens.

Do not force the dashboard's exact two-column layout onto every feature page. Use the appropriate layout for tables, detail views, transcripts, settings and forms while preserving shared visual language.

## 7.2 Sidebar behavior

- Group navigation by product domain.
- Use consistent line icons and compact labels.
- Clearly distinguish active, hover, focus and disabled states.
- Display only routes permitted by the user's effective permissions.
- Support collapsed/expanded behavior if it improves usable width.
- Preserve clear tooltips/accessible names when collapsed.
- Keep the selected item treatment close to the reference: light surface, rounded corners and readable dark label.
- Avoid excessive nested navigation depth.

## 7.3 Header behavior

- Compact, aligned header.
- Breadcrumb/page title where helpful.
- Search only when connected to a real search capability.
- Organization switcher only for users with multiple authorized memberships.
- Notification indicator only when a real notification source exists.
- Profile menu with secure session actions.
- Do not add decorative utility icons without a real action.

---

# 8. Component system and interaction quality

Build a small, consistent design system before duplicating patterns across pages.

Minimum shared components:
- App shell, sidebar, topbar, breadcrumbs.
- Page header and action area.
- Cards and metric cards.
- Buttons and icon buttons.
- Text input, search input, textarea, select, date picker and filters.
- Dialog, confirmation dialog, dropdown, popover and tabs.
- Data table, pagination, sorting and filter toolbar.
- Status badge and tooltip.
- Chart container, chart legend and metric annotation.
- Timeline/activity feed.
- Transcript segment and evidence reference.
- Audio player only when authorized playback is supported.
- Toast, alert, inline validation and error panel.
- Skeleton/loading state.
- Empty state and no-permission state.
- Responsive navigation drawer.

## 8.1 Icon system

- Use one consistent icon family already present in the repository; if none exists, propose one before adding it.
- Use a consistent stroke width, size scale and alignment.
- Icons must communicate recognizable actions or categories.
- Icon-only controls require accessible names and tooltips where appropriate.
- Do not use emojis or mix filled and outlined icon families arbitrarily.
- Icons may have subtle hover/press/focus microinteractions, but must remain legible and stable.

## 8.2 Hover and pointer interactions

Use deliberate, low-amplitude interactions:
- Cards may subtly elevate or strengthen their outline on hover when clickable.
- Buttons may adjust shade, border or elevation.
- Navigation items may use a restrained background transition.
- Table rows may show a subtle hover surface.
- Icons may shift opacity, colour or scale slightly when their parent control is hovered/focused.
- Charts may reveal precise tooltips and highlighted data points.
- Interactive affordances must also work with keyboard focus and touch.

Do not make non-interactive cards look clickable. Do not require a mouse hover to reveal essential information or actions.

## 8.3 Shimmer and loading effects

Shimmers must use the approved palette and remain subtle:
- Use pale lavender-grey/white tonal movement, not bright blue or rainbow shimmer.
- Shimmer is for skeleton/loading placeholders only, not permanent decoration.
- Match skeleton geometry to the component being loaded.
- Stop shimmer when loading ends.
- Respect `prefers-reduced-motion`.
- Provide a static skeleton or progress indicator when motion is reduced.
- Avoid shimmer on every card simultaneously if it creates visual noise.

## 8.4 Microinteractions

Provide small, consistent feedback for:
- Button press/release.
- Icon button hover/focus/press.
- Sidebar selection.
- Dropdown and menu open/close.
- Tabs and segmented controls.
- Filter application/removal.
- Form validation and successful save.
- Task completion.
- Pipeline stage change.
- Copy actions.
- Upload and processing progress.
- AI analysis state changes.
- Toast/notification entry and dismissal.

Microinteractions must communicate state and causality. Never animate a successful save before the server confirms it. Failed actions must visibly recover and must not leave the UI in a false success state.

---

# 9. Motion and animation system

The requested web motion stack is **Lenis + GSAP**, with **Three.js only where actual 3D rendering is justified**.

Important technical distinction:
- **Lenis** is the smooth-scrolling library (the requested name was written as “Lennis”; use the package/library named Lenis).
- **GSAP** is the animation/timeline engine for orchestrating UI motion and animating properties.
- **Three.js** is the 3D rendering engine if the design genuinely requires 3D objects/scenes. GSAP can animate Three.js objects, but GSAP alone is not a 3D renderer.

Do not add Three.js solely because it sounds impressive. First establish what 3D visual genuinely improves the product.

## 9.1 Lenis — smooth scrolling

Use Lenis for smooth page scrolling only where it improves the experience and remains compatible with browser behavior.

Requirements:
- Integrate once at the application-shell level; do not instantiate a separate Lenis controller on every page.
- Avoid double RAF loops or competing scroll controllers.
- Keep native scrolling behavior for textareas, dropdowns, dialogs, nested scroll regions and data tables.
- Preserve keyboard navigation, anchor links, browser history and focus scrolling.
- Do not hijack scroll in ways that make long tables or dense CRM pages harder to use.
- Disable or simplify smooth scrolling for `prefers-reduced-motion`.
- Test touch devices and trackpads; do not assume desktop wheel behavior represents mobile.
- Ensure route changes and scroll restoration behave correctly.
- Avoid Lenis on pages/containers where it conflicts with native nested scrolling.

## 9.2 GSAP — motion orchestration

Use GSAP for intentional, short, purposeful animation:
- Page/section entrance when it helps orientation.
- Sidebar or navigation state transitions.
- Card and panel reveal in limited contexts.
- Dropdown, dialog and popover transitions where not already handled by the component primitive.
- Chart/data visual transitions that do not distort values.
- Small icon feedback.
- Optional 3D scene animation when paired with Three.js.

Requirements:
- Prefer transform and opacity for performance.
- Avoid animating layout-heavy properties repeatedly.
- Scope and clean up animations when React components mount/unmount.
- Avoid duplicate timelines after route changes or React Strict Mode effects.
- Do not animate every card every time a user navigates.
- Keep durations and easing consistent and document them in tokens.
- Motion must never delay a critical action or block interaction.

## 9.3 Three.js and floating 3D objects

Three.js is optional and must be justified by a clear product/design purpose.

Possible restrained uses:
- A small brand/illustrative 3D element on an appropriate onboarding or empty state.
- A limited visual moment in a non-critical overview area if it does not compete with business information.

Strict rules:
- Do not put floating 3D objects behind tables, transcripts, forms, charts or operational data.
- Do not make the dashboard look like a gaming interface or AI landing page.
- Do not use heavy 3D scenes as a default page background.
- Do not create constant motion in the user's peripheral vision.
- Provide a static fallback for low-powered devices, reduced motion and WebGL failure.
- Lazy-load 3D bundles only on routes/components that need them.
- Pause rendering when the scene is off-screen or the tab is hidden.
- Set a strict performance budget and monitor bundle size, GPU use and frame rate.
- Do not render sensitive customer/call data into a canvas scene.
- Use GSAP to animate Three.js objects only when needed; keep scene ownership and cleanup explicit.

The SaaSlu reference itself is primarily a restrained business dashboard. 3D must remain an optional accent and must never undermine reference fidelity.

## 9.4 Motion tokens

Create central tokens and tune them through visual testing. Initial values:

| Token | Starting value | Use |
|---|---:|---|
| `motion.fast` | 120 ms | Icon/button feedback |
| `motion.normal` | 180 ms | Hover, focus, small state change |
| `motion.panel` | 220 ms | Popover, drawer, compact panel |
| `motion.section` | 300 ms | Limited section entrance |
| `motion.easing-standard` | `power2.out` or equivalent | General UI transition |
| `motion.easing-emphasis` | `power3.out` or equivalent | Rare emphasis |
| `motion.distance-small` | 4 px | Small positional feedback |
| `motion.scale-hover` | 1.01 | Very subtle clickable-card emphasis |

These are starting values, not mandatory animation on every component. Reduced-motion mode must replace non-essential movement with immediate state changes or opacity-only transitions.

## 9.5 Motion accessibility

- Respect `prefers-reduced-motion`.
- Do not use parallax or large movement as the only way to understand a page.
- No flashing, strobing, rapid pulsing or perpetual shimmer.
- Avoid auto-playing decorative animation in dense workspaces.
- Never communicate status through motion alone.
- Provide keyboard and touch parity for every interactive behavior.

---

# 10. Data integration and real application behavior

The frontend must be connected to the actual backend. It must not become a separate mock product.

Rules:
- Inspect the actual backend endpoints and OpenAPI/API contracts before implementing each feature.
- Use typed request and response models.
- Do not invent endpoints, properties, enums or status values.
- Do not store business-critical records only in local storage or component state.
- Use server state caching at the route/feature level with tenant-aware cache keys.
- Paginate large lists; never load all tenant records by default.
- Show stale-data and refresh states where appropriate.
- Handle concurrent edits and server validation errors.
- Do not show optimistic success for irreversible operations before server confirmation.
- Use idempotent request patterns where the API requires them.
- Use real-time SSE or another approved transport only after confirming the backend contract and authorization semantics.
- Do not poll aggressively when a supported event stream or reasonable refresh strategy exists.
- Do not send secrets or privileged provider credentials to the browser.

## 10.1 Data states required on every relevant screen

Every data-driven screen must define:
- Initial loading.
- Empty/no records.
- Success.
- Validation failure.
- Permission denied.
- Network/offline where relevant.
- Server/provider failure with safe retry.
- Partial data when one widget fails but other content remains usable.
- Stale data or refresh status where applicable.

Use synthetic seed data only in development/test environments and label demo content clearly. Production screens must not silently fall back to fake data.

## 10.2 AI-specific frontend rules

- Clearly label AI-generated output.
- Display processing status and failure states.
- Link insights to evidence references where available.
- Show uncertainty and missing evidence honestly.
- Distinguish AI suggestions from verified CRM fields.
- Provide review/correction affordances only where backend support and permissions exist.
- Never imply AI has listened to audio if no eligible audio was processed.
- Never fabricate a transcript or summary to make the screen appear complete.
- Consequential CRM changes or external messages require the approval behavior defined by the SRS.

---

# 11. Responsive behavior

The web application is desktop-first for the business owner's management workspace, but it must remain usable on tablet and narrow screens.

### Desktop
- Sidebar and topbar remain stable.
- Use multi-column dashboard composition similar to the reference.
- Preserve the optional right-side summary rail when it adds useful context.
- Use dense but readable tables and charts.

### Tablet
- Collapse or narrow the sidebar.
- Reduce grid columns deliberately.
- Move the right rail below primary content when necessary.
- Preserve key actions and filter usability.

### Mobile web
- Use compact navigation/drawer patterns.
- Single-column card layout.
- Avoid squeezing desktop tables into unreadable columns.
- Use responsive table strategies such as priority columns, detail navigation or intentional horizontal scrolling.
- Keep form controls and action targets touch-friendly.
- This is responsive web, not the native employee Android application.

Use project breakpoints if established. If none exist, propose a documented breakpoint scale and verify it with screenshots rather than scattering arbitrary media queries.

---

# 12. Accessibility and usability

Minimum requirements:
- Semantic HTML.
- Keyboard navigation for all interactive controls.
- Visible focus styles consistent with the palette.
- Accessible labels for icon-only buttons.
- Correct heading hierarchy.
- Dialog focus management and Escape behavior.
- Form labels, help text and associated validation messages.
- Sufficient contrast for text and controls.
- Do not use colour alone for status.
- Touch targets appropriate for touch devices.
- Reduced-motion support.
- Screen-reader-friendly status updates for async operations.
- Charts with accessible summaries or data alternatives.
- Tooltips must not contain the only copy of essential information.

Do not sacrifice accessibility to imitate a screenshot.

---

# 13. Performance and reliability

- Keep the initial dashboard route lean.
- Lazy-load heavy charts, editors, audio players and 3D scenes when appropriate.
- Avoid loading Three.js globally if only one optional component uses it.
- Use dynamic imports for browser-only animation/3D modules.
- Avoid unnecessary client components and re-renders.
- Virtualize only when measured list sizes justify it.
- Optimize images and icons; avoid shipping oversized decorative assets.
- Prevent layout shifts with stable skeleton dimensions and reserved media space.
- Avoid long-running main-thread animations.
- Monitor Core Web Vitals and route-level bundle sizes.
- Ensure animation failure never blocks core business workflows.
- Provide graceful behavior when WebGL, SSE or browser APIs are unavailable.

Performance budgets should be measured in the actual repository and target devices. Do not invent a passing performance result.

---

# 14. Testing and visual quality assurance

Antigravity must not mark a frontend feature complete merely because it renders.

## 14.1 Required test layers

- TypeScript type checks.
- Lint and formatting checks.
- Unit tests for formatting, permission-driven UI logic and frontend utilities.
- Component tests for shared primitives and forms.
- Route/integration tests for loading, empty, error and success states.
- Browser E2E tests for critical user workflows.
- Accessibility checks.
- Responsive viewport checks.
- Visual regression/screenshot comparison for core pages.
- API contract tests against actual backend contracts.
- Authorization visibility tests, while recognizing backend authorization is authoritative.

## 14.2 Required web workflows to verify

At minimum, based on implemented backend capability:
- Sign in and sign out.
- Organization selection/switching.
- Permission-based navigation and direct-route denial.
- Dashboard data loading and partial failure.
- CRM list, detail, create/edit and validation.
- Pipeline stage update and failure recovery.
- Task creation/assignment/completion.
- Call list/detail and processing-state display.
- Transcript/evidence display when available.
- Team/role management within permissions.
- Analytics filtering and date-range behavior.
- Session expiry and tenant cache clearing.

## 14.3 Visual comparison procedure

Use the supplied SaaSlu screenshot as the primary visual reference.

For each major page:
1. Capture a screenshot at a comparable viewport.
2. Compare overall shell, sidebar proportions, header, workspace background, card layout and information density.
3. Compare exact published palette values and the sampled lavender canvas.
4. Check fine lavender outlines, border opacity, radius and shadows.
5. Compare typography hierarchy, table density, card padding and gaps.
6. Inspect hover, focus, pressed, loading and disabled states.
7. Check responsive layouts.
8. Record deviations and fix the largest visual differences first.

Do not claim a numerical 98% similarity score unless a defined, reproducible visual comparison method supports that score. Treat “98% similar” as the owner's high-fidelity visual target, not a fabricated test result.

---

# 15. Implementation sequence for Antigravity

Implement the web frontend in vertical slices. Do not generate all screens as disconnected mockups.

## Frontend Phase A — Repository and API discovery
- Inspect repository and current backend.
- Read SRS, AGENTS, DESIGN_TOKEN and relevant research.
- Inventory real endpoints, DTOs, auth/session behavior and permission model.
- Identify existing frontend components and preserve useful work.
- Produce a route map, component inventory, API-to-screen map and implementation plan.
- Record all missing API dependencies instead of fabricating them.

**Exit gate:** Owner can review the screen/API map; no unknown API has been silently assumed.

## Frontend Phase B — Design foundation and application shell
- Set up Next.js App Router structure consistent with repository.
- Implement CSS variables and Tailwind token mapping.
- Build typography, colour, spacing, border, radius, shadow and motion tokens.
- Build app shell, sidebar, topbar, breadcrumbs and responsive navigation.
- Build shared primitives and icon conventions.
- Integrate Lenis once at the application shell if it passes scroll/accessibility tests.
- Establish reduced-motion behavior.
- Add screenshot baseline.

**Exit gate:** Shell visually matches the approved design direction and passes basic responsive/accessibility checks.

## Frontend Phase C — Authentication, organization and permissions
- Integrate actual authentication/session contract.
- Implement active organization context.
- Build permission-aware route/navigation behavior.
- Implement session expiry, logout and tenant cache clearing.
- Test direct URL access and role-specific navigation.

**Exit gate:** Frontend behavior reflects backend authorization; backend remains authoritative.

## Frontend Phase D — Owner dashboard and core CRM
- Build overview using real API data.
- Build leads, contacts, accounts, opportunities, pipeline, activities and tasks screens according to backend availability.
- Implement real filters, search, sorting, pagination and detail pages.
- Add loading, empty, partial, error and permission states.
- Add end-to-end tests.

**Exit gate:** Core management workflows persist through the backend and pass authorization tests.

## Frontend Phase E — Calls and AI intelligence
- Build call/recording list and detail.
- Show real recording lifecycle and source status.
- Build transcript and evidence presentation where data exists.
- Build AI summaries/recommendations/review UI according to approved API and permission behavior.
- Add upload/processing progress only where backend exposes it.
- Test failure, retry and unsupported-source states.

**Exit gate:** No fabricated AI output or unsupported recording claims; evidence and provenance are clear.

## Frontend Phase F — Team, analytics, settings and audit
- Build team/hierarchy, users, roles and permissions according to implemented scope.
- Build analytics from defined backend metrics.
- Build integrations/settings and audit/data governance screens where supported.
- Test role/scope behavior and exports if available.

**Exit gate:** Owner/admin operational workflows are connected and verified.

## Frontend Phase G — Motion polish and final QA
- Add measured hover effects, icon microinteractions, palette-aware loading shimmers and selected GSAP transitions.
- Add optional Three.js visuals only if justified and approved.
- Tune Lenis behavior and verify nested scroll containers.
- Run visual comparison at target viewports.
- Run performance, accessibility, E2E and responsive tests.
- Remove unused dependencies, dead code, debug UI and development fixtures.

**Exit gate:** Motion is polished but restrained; no core interaction depends on animation; all tests and build checks are honestly reported.

## Future Phase H — Native Android employee app
Do not begin until the owner approves the Android phase. Reuse backend API contracts, shared semantic design tokens and product terminology. Select native Android technology according to the approved SRS/decision record. Build native employee workflows and mobile-specific motion, navigation and offline behavior. Do not reuse web-only animation libraries.

---

# 16. Definition of Done for each frontend feature

A feature is complete only when all applicable points are satisfied:

- [ ] Requirement and permission scope traced to the SRS.
- [ ] Actual API contract inspected and used.
- [ ] UI implemented using shared design tokens and components.
- [ ] Responsive layout implemented.
- [ ] Loading, empty, error, validation and permission states covered.
- [ ] Keyboard and focus behavior verified.
- [ ] Motion respects reduced-motion and does not block interaction.
- [ ] No fake production data or fake success behavior.
- [ ] Tenant-scoped state/cache is correctly isolated and cleared.
- [ ] Tests added and actually executed.
- [ ] Build, lint and type checks run.
- [ ] Visual screenshot reviewed against the reference.
- [ ] Documentation updated where architecture/API/design decisions changed.
- [ ] Remaining limitations and unverified behavior reported honestly.

---

# 17. Required Antigravity delivery report

At the end of each implementation phase, report:

1. Phase and requirements completed.
2. Screens/routes implemented.
3. Shared components and design tokens added/changed.
4. API endpoints/contracts consumed.
5. Permission and tenant behavior verified.
6. Motion/animation features implemented and reduced-motion behavior.
7. Tests actually run and their results.
8. Screenshot/visual QA results and known deviations.
9. Performance/accessibility findings.
10. Blockers, assumptions and owner decisions required.
11. Files changed and any migrations/API changes coordinated with backend.

Never report a route, feature, animation, test or visual match as complete unless it has been implemented and verified.

---

# 18. Final non-negotiable instruction

**Build DialNest as a real business management product with a distinctive, carefully executed SaaSlu-inspired visual identity.**

The first deliverable is the **web application for business owners and administrators**. The native Android employee application comes later. Both clients share the same backend and database.

The frontend must be polished, coherent, responsive, accessible, secure-by-design and unmistakably non-AI-generic. Visual polish must never replace correct backend integration, tenant isolation, permissions, data integrity or honest system states.
