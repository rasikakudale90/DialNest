# DialNest — One-Shot Implementation SRS for Google Antigravity

**Document ID:** MAT-SRS-001  
**Version:** 2.1 — One-Shot Agent-Ready Implementation Specification  
**Date:** 8 December 2026  
**Status:** Implementation specification; owner decisions and explicitly open items are labelled  
**Product:** DialNest — Multi-tenant CRM and AI Call Intelligence Platform  
**Primary implementation agent:** Google Antigravity  

> **How to use this document:** This v2.1 document adds the implementation contract, repository architecture, environment rules, phase gates, verification rules, and Antigravity operating instructions. The complete v1.1 consolidated requirements baseline is reproduced later in this file without intentionally changing its requirement wording. Read both parts as one specification. If a v2.x implementation rule conflicts with a v1.1 product requirement, do not silently choose: record the conflict in `docs/decisions/` and request owner resolution.

---

# PART I — IMPLEMENTATION CONTRACT

## 0. Normative language and decision status

The terms **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are normative.

Every technical choice MUST be labelled as one of:

- **Confirmed:** explicitly selected by the product owner.
- **Recommended baseline:** a proposed default to make implementation planning concrete; it is not represented as owner approval.
- **Open:** requires a decision or feasibility validation before the affected feature is considered complete.
- **Blocked:** cannot proceed safely or honestly until an external dependency, permission, policy, or decision is available.

### 0.1 Confirmed decisions for this version

| Area | Decision | Status |
|---|---|---|
| Product name | DialNest | Confirmed |
| Market | India-first | Existing product direction |
| Product scope | Multi-tenant CRM + AI call intelligence; staged complete scope | Existing product direction |
| Client platforms | Android employee app + web management application | Confirmed product scope |
| Web framework | Next.js | Confirmed |
| Web language | TypeScript | Confirmed |
| Web styling | Tailwind CSS | Confirmed by product owner for v2.0 |
| Development approach | Google Antigravity AI agent, implementation in explicit phases | Confirmed |
| Dashboard reference discovery | Product owner will run dashboard crawling in Antigravity | Confirmed; exact command still to be inserted |
| Environment configuration | Strict environment-driven configuration; no hardcoded secrets or environment-specific values | Confirmed by product owner |

### 0.2 Decisions that must not be falsely presented as confirmed

The v1.1 baseline leaves backend framework, Android implementation technology, database/tenancy implementation, authentication provider, object storage, AI provider/model, queue, hosting, notifications, real-time transport, search, observability, retention schedule, consent policy, pilot workflows, AI thresholds, SLOs, and migration scope open unless a separate owner-approved decision record exists in the repository.

Antigravity MUST inspect the existing repository and decision records before selecting these. If no approved decision exists, it MUST create a recommendation with trade-offs and mark it `PROPOSED`; it MUST NOT silently claim that the owner approved it. Where a choice is needed to scaffold code, use an adapter/interface and a clearly documented provisional implementation. Do not build a deep provider dependency around an unapproved vendor.

### 0.3 Existing project constraints to carry forward

- Prefer free-tier tooling during development and initial experimentation where feasible. Free tiers are not a production reliability guarantee.
- Do not promise ₹0 production operation, uptime, throughput, storage, or AI usage unless current provider limits and measured workload prove it.
- Keep the architecture modular and avoid premature microservices. Separate API and background-worker deployment boundaries may be used without forcing every domain into a separate service.
- Do not promise universal Android SIM call recording. Manual authorized audio import/upload is the P0 fallback.
- Do not bypass Android, OEM, dialer, carrier, app-distribution, privacy, or legal restrictions.
- Do not access private WhatsApp call audio or bypass platform controls.
- AI is assistive, evidence-linked, reviewable, and uncertainty-aware by default.

## 1. Product implementation objective

Build a production-oriented, India-first, multi-tenant CRM and AI call-intelligence application with:

1. A responsive Next.js web management workspace.
2. An Android employee application.
3. A secure backend API and domain layer.
4. An asynchronous recording/AI processing worker.
5. A tenant-safe data and file-storage layer.
6. A documented integration boundary for authentication, AI, notifications, and external recording sources.
7. Automated tests, operational visibility, deployment configuration, and maintainable documentation.

The application MUST be implemented from the requirements and acceptance criteria in this document. The agent MUST NOT reduce the product to a static UI prototype or a collection of disconnected demo screens.

## 2. Antigravity execution rules

### 2.1 First action: inspect, do not overwrite

Before editing any file, Antigravity MUST:

1. Inspect the complete repository tree, Git status, active branch, package manifests, lockfiles, existing environment examples, database migrations, tests, and README files.
2. Identify existing working functionality, unfinished modules, duplicated code, and generated files.
3. Identify the framework/runtime versions already in use and avoid unnecessary major-version upgrades.
4. Create `docs/implementation/REPOSITORY_AUDIT.md` with the observed state, risks, existing conventions, and proposed changes.
5. Create `docs/implementation/IMPLEMENTATION_PLAN.md` mapping every phase and P0 requirement to modules and tests.
6. Preserve valid existing code and user work. Never delete or replace a working feature merely to match a preferred scaffold.
7. If the repository is empty, create the structure in Section 5. If it already has a structure, migrate incrementally and document deviations rather than performing a destructive rewrite.

### 2.2 Competitor web-app crawling and reference discovery

**Primary competitor reference supplied by the product owner:**

- **Product:** CallOS
- **Starting URL:** <https://callos.in/>
- **Purpose:** Conduct a structured product and UX reconnaissance of the publicly accessible CallOS web experience so DialNest can learn from relevant workflows, information architecture, interaction patterns, dashboard organization, and feature presentation.
- **Execution environment:** Google Antigravity, using its available browser/navigation/crawling capability. The product owner will initiate and supervise the crawl inside Antigravity. Do not invent a terminal command or claim that a particular CLI command exists. If Antigravity requires a command or tool invocation, ask the owner to provide/approve the exact invocation rather than guessing.

**Antigravity crawl instruction — execute this task before finalizing DialNest dashboard UX:**

> Open <https://callos.in/> in the Antigravity browser and systematically inspect the CallOS website and any publicly accessible application experience linked from it. Start from the supplied URL, identify the product's public navigation and entry points, and follow relevant links into product, feature, pricing, sign-in, sign-up, demo, help, and application pages where access is legitimately available. If the actual workspace is behind authentication, stop at the authentication boundary and ask the product owner to provide an authorized test account or perform the authenticated portion themselves. Do not bypass authentication, access controls, paywalls, rate limits, or technical restrictions. Do not create accounts, submit forms, contact anyone, trigger purchases, or modify/delete data without explicit owner approval.
>
> Crawl and document the experience as evidence, not as a visual-copy exercise. Inspect the available desktop, tablet, and mobile layouts; navigation hierarchy; dashboard shell; page-level information architecture; tables and filters; search; forms; detail views; charts and KPIs; call/recording workflows; AI insight presentation; CRM/customer views; tasks and follow-ups; team/role views; settings; onboarding; notifications; and visible empty, loading, error, disabled, and permission states. Only mark a feature as present when it is directly observed. Label inaccessible, inferred, or unverified functionality accordingly.
>
> Capture screenshots and route/page evidence where Antigravity supports it. For each observed workflow, record the starting screen, user action, visible result, relevant UI state, and any observed validation or failure behavior. Do not infer hidden backend architecture, database design, APIs, permissions, AI model behavior, or reliability from the UI alone.

**Required crawl outputs (save in the DialNest repository):**

1. `docs/competitor-research/callos/CALLOS_CRAWL_SUMMARY.md` — crawl date, start URL, browser/viewport details, access limitations, pages/routes visited, and overall findings.
2. `docs/competitor-research/callos/CALLOS_PAGE_INVENTORY.md` — page/route inventory with page purpose, navigation path, visible modules, and access status.
3. `docs/competitor-research/callos/CALLOS_FEATURE_MATRIX.md` — observed CallOS capabilities mapped against existing DialNest SRS requirements; use `Observed`, `Partially observed`, `Not observed`, `Inaccessible`, or `Unverified`. “Not observed” MUST NOT be interpreted as “does not exist.”
4. `docs/competitor-research/callos/CALLOS_WORKFLOW_NOTES.md` — step-by-step notes for observable user journeys and interaction states.
5. `docs/competitor-research/callos/CALLOS_UX_AUDIT.md` — information architecture, navigation, dashboard composition, responsive behavior, interaction patterns, accessibility observations, and usability strengths/weaknesses supported by evidence.
6. `docs/competitor-research/callos/CALLOS_EVIDENCE_INDEX.md` — screenshot filenames, page URLs, timestamps, viewport, and the specific observation each item supports. Do not store credentials, session tokens, personal data, or sensitive customer information.
7. `docs/competitor-research/callos/DIALNEST_COMPETITIVE_GAP_ANALYSIS.md` — feature gaps, potential differentiators, opportunities, risks, and recommended DialNest changes with traceability to existing requirement IDs or proposed new IDs.

**Crawl coverage checklist:**

- Public landing page and product positioning.
- Main navigation, footer navigation, and information architecture.
- Product/features pages and any publicly visible product tours or demos.
- Pricing/plans and plan comparison, if publicly available.
- Sign-in/sign-up/onboarding entry points, without crossing an authentication boundary without authorization.
- Dashboard shell and primary navigation, if an authorized demo/workspace is available.
- CRM/customer/contact/lead views, if observable.
- Call history, recording upload/import, call detail, transcript, AI summary, and insight views, if observable.
- Follow-up/task/reminder workflows, if observable.
- Team, employee, manager, role, and permission-related screens, if observable.
- Reports, analytics, filters, search, exports, and date-range controls, if observable.
- Organization settings, integrations, notifications, and profile settings, if observable.
- Responsive behavior and accessibility basics.
- Empty, loading, error, validation, disabled, and permission-denied states.

**Rules for translating competitor findings into DialNest requirements:**

- The existing DialNest SRS remains the source of truth for DialNest scope, product behavior, security, privacy, and architecture. Competitor observations do not automatically become requirements.
- Preserve the distinction between `Observed`, `Inferred`, `Not observed`, and `Inaccessible`. Every material finding must cite its URL and screenshot/evidence identifier where available.
- Compare CallOS against DialNest's existing requirements first. Do not create duplicate requirements for capabilities already covered.
- Recommend additions only when they improve user value, solve a documented gap, or create a meaningful DialNest differentiator. Assign new requirement IDs using the existing naming convention and mark them `PROPOSED` until the product owner approves them.
- Classify each proposed addition as P0, P1, or P2 and explain scope, dependencies, security/privacy implications, effort, and acceptance criteria.
- Do not copy CallOS source code, proprietary text, branding, logos, illustrations, photography, paid assets, or distinctive visual identity. Use the research to understand patterns and user problems, then design an original DialNest experience with DialNest branding and design tokens.
- Do not claim CallOS has a capability unless it was directly observed or supported by reliable public documentation. Do not infer its internal technology stack from appearance.
- Do not scrape or retain personal/customer data. Use synthetic examples in notes and screenshots where possible; redact any accidentally captured personal or sensitive information.
- If pages are unavailable, blocked, or require credentials, document the limitation and continue with publicly accessible evidence. Do not bypass restrictions.
- Do not let competitor crawling delay unrelated backend, data-model, security, or API work. Complete the research phase and reconcile findings before locking the dashboard UX.

**After the crawl, Antigravity MUST also produce these DialNest design artifacts:**

- `docs/design/SCREEN_MAP.md` mapping each relevant observed reference screen to a proposed DialNest route and role.
- `docs/design/DESIGN_TOKENS.md` defining DialNest-owned tokens for color, typography, spacing, radius, elevation, borders, breakpoints, and motion.
- `docs/design/COMPONENT_INVENTORY.md` with reusable DialNest components, variants, states, and accessibility expectations.
- `docs/design/REFERENCE_TO_REQUIREMENT_TRACEABILITY.md` linking each adopted pattern or proposed feature to its evidence and DialNest requirement ID.

The competitor audit is a research input, not a mandate to reproduce CallOS. DialNest MUST retain its own product identity, multi-tenant security model, evidence-grounded AI behavior, India-first requirements, and phased scope.

### 2.3 Exact implementation discipline

For every requirement or feature, Antigravity MUST:

1. Identify its requirement ID and priority.
2. Identify actor, permission, tenant scope, data inputs, outputs, state transitions, and failure states.
3. Identify dependencies and API/data contracts before implementing UI behavior.
4. Implement the complete vertical slice: persistence/API, authorization, UI, validation, errors, audit where applicable, and tests.
5. Run relevant lint, type-check, unit, integration, security, and end-to-end tests.
6. Record implementation status and verification evidence in the traceability matrix.
7. Report files changed, commands run, test results, known limitations, and deferred work.

A feature is **not complete** because its screen renders. It is complete only when the required behavior is implemented, authorization is enforced server-side, data persists correctly, errors are handled, and acceptance tests pass.

### 2.4 Prohibited shortcuts

Antigravity MUST NOT:

- Create placeholder buttons, dead links, fake dashboards, hardcoded chart values, mock success messages, or nonfunctional forms in production paths.
- Return success from an API without performing the requested operation.
- store important business data only in browser state or local mock arrays.
- hardcode credentials, API keys, tokens, service URLs, tenant IDs, user IDs, environment names, or provider secrets.
- expose service-role keys, private keys, AI keys, database credentials, or privileged tokens to browser code or Android client bundles.
- trust client-side role checks as authorization.
- accept a client-provided tenant ID without server-side membership validation.
- silently swallow exceptions or turn failures into success states.
- retry non-idempotent actions without an idempotency strategy.
- claim a provider integration works without a real test or a documented sandbox result.
- remove existing tests just to obtain a green test run.
- mark tests as passed when they were not executed.
- commit `.env` files, secrets, private recordings, customer PII, or production exports.
- introduce a new library, service, paid provider, or major architecture dependency without documenting its purpose, cost, license, and alternatives.

## 3. System architecture principles

### 3.1 Architecture style

Use a **modular monolith for the backend domain** as the default architecture recommendation unless repository evidence or measured requirements justify a different approach. Keep the API process and asynchronous worker process independently runnable/deployable. Do not create a network of microservices for each domain in the initial release.

The architecture MUST enforce clear boundaries between:

- Web presentation.
- Android presentation.
- API transport and request validation.
- Authentication and authorization.
- Tenant context resolution.
- Domain/business logic.
- Persistence and migrations.
- File/object storage.
- Background jobs and event handling.
- AI provider adapters and prompt/version management.
- Notifications and external integrations.
- Observability and audit.

### 3.2 Logical component view

```text
Web Browser
  └── Next.js + TypeScript + Tailwind CSS
        └── Typed API client / session handling
              └── Backend API
                    ├── Identity & Membership
                    ├── Organization & RBAC
                    ├── CRM (Leads, Contacts, Accounts, Deals, Tasks, Activities)
                    ├── Recording Intake & Lifecycle
                    ├── AI Intelligence & Review
                    ├── Analytics & Reporting
                    ├── Workflow & Notifications
                    ├── Audit & Data Governance
                    └── Integration Adapters
                          ├── Database
                          ├── Private Object Storage
                          ├── Queue / Redis (decision required)
                          └── External AI / Email / Telephony providers

Android Employee App
  └── Authenticated API + authorized upload flow

Background Worker
  ├── Recording validation
  ├── Audio preprocessing (only when required and permitted)
  ├── Transcription / AI analysis
  ├── Result persistence and evidence references
  ├── Retry / dead-letter handling
  └── Notifications / event publication
```

### 3.3 Domain boundary rules

- A domain module owns its business rules and data access; other modules call its public service/interface rather than reaching into its private internals.
- Shared code MUST be limited to genuinely shared primitives, contracts, configuration, and utilities.
- Circular dependencies between domain modules are prohibited.
- Controllers/routes MUST remain thin: parse, authenticate, authorize, validate, call domain service, map response.
- Database transactions MUST be managed in the service/use-case layer where business consistency requires them.
- Background jobs MUST invoke the same domain services as synchronous API operations; they MUST NOT duplicate business rules.
- External provider SDKs MUST be isolated behind adapters to permit replacement and testing.

## 4. Technology baseline and decision register

### 4.1 Confirmed frontend implementation

| Layer | Required technology | Rule |
|---|---|---|
| Web framework | Next.js | Use App Router for new implementation unless existing repository is already consistently using another supported routing structure; document exception. |
| Language | TypeScript | Strict mode enabled; avoid `any`; validate untrusted input at runtime. |
| Styling | Tailwind CSS | Use shared tokens and component variants; do not scatter arbitrary values across pages. |
| UI components | Project-owned accessible component layer | A component library may be adopted only after audit and documented decision. |
| Forms | Typed schema-backed validation | Client validation improves UX; server validation is authoritative. |
| API communication | Typed API client generated from or aligned with OpenAPI | No ad hoc fetch logic duplicated across features. |
| Testing | Unit/component + browser E2E | Tests must cover permission-sensitive and tenant-sensitive flows. |

### 4.2 Proposed backend and infrastructure baseline — approval status required

The earlier project discussion has considered Python/FastAPI, PostgreSQL/Supabase, Supabase Auth/Storage, Gemini, Redis, Celery, SSE, Brevo, and Vercel/Render-style hosting. These are candidate choices, not automatically approved by this SRS. Antigravity MUST search the repository for an owner-approved decision record before treating any candidate as fixed.

| Area | Candidate baseline | Status / required action |
|---|---|---|
| Backend API | Python + FastAPI | Proposed; confirm repository and owner decision |
| Database | PostgreSQL | Strong recommendation; finalize tenant enforcement and migration strategy |
| Identity | Supabase Auth or equivalent OIDC provider | Open; define session validation and server-side authorization |
| Object storage | Private S3-compatible or Supabase Storage bucket | Open; prove signed access, lifecycle, and deletion |
| AI | Gemini through provider adapter | Candidate; validate Indian languages, accuracy, privacy, quotas, and cost |
| Queue | Redis + Celery | Candidate; prove durability/retry behavior and free-tier suitability |
| Real-time | Server-Sent Events (SSE) | Candidate; define reconnect, authorization, and event replay semantics |
| Email | Brevo | Candidate; email only, not a push notification provider |
| Push | Firebase Cloud Messaging (FCM) | Open; separately approve and implement if required |
| Web hosting | Vercel or equivalent | Open; confirm environment and server runtime constraints |
| API/worker hosting | Render or equivalent | Open; verify worker availability, sleeping behavior, quotas, and cost |
| Android | Native Kotlin recommended | Open; validate recording/device requirements before committing |

No vendor-specific implementation may be treated as approved solely because it appears in this table. The chosen implementation MUST be captured in an ADR under `docs/decisions/` with date, owner status, rationale, alternatives, risks, costs/free-tier limits, migration path, and rollback plan.

### 4.3 Dependency selection policy

Before adding a dependency, record:

- Exact package and version range.
- Why native/platform functionality is insufficient.
- License and maintenance status.
- Security posture and known vulnerabilities.
- Bundle/runtime impact.
- Free-tier or usage cost implications.
- Whether the dependency is replaceable behind an interface.

Pin versions through lockfiles. Avoid floating wildcard versions. Apply security updates deliberately and run regression tests.

## 5. Standard repository structure

### 5.1 Canonical monorepo target

If the repository is empty, use this structure. If it already contains code, map the existing layout to these responsibilities and migrate incrementally; do not destructively recreate it.

```text
DialNest/
├── apps/
│   ├── web/                         # Next.js App Router web application
│   │   ├── public/                  # Public, non-sensitive static assets only
│   │   ├── src/
│   │   │   ├── app/                 # Routes, layouts, loading/error boundaries
│   │   │   ├── components/          # Shared presentational components
│   │   │   ├── features/            # Feature-owned UI, hooks, schemas, API calls
│   │   │   ├── hooks/               # Cross-feature hooks only
│   │   │   ├── lib/                 # API client, auth helpers, utilities
│   │   │   ├── providers/           # React context providers
│   │   │   ├── styles/              # Global styles and Tailwind entry
│   │   │   └── types/               # Web-only types; shared contracts elsewhere
│   │   ├── tests/                   # Web unit/component tests
│   │   ├── next.config.*
│   │   ├── tailwind.config.*        # If required by installed Tailwind version
│   │   ├── postcss.config.*
│   │   └── package.json
│   └── android/                     # Android application (technology decision open)
│       ├── app/
│       ├── core/                    # Shared Android infrastructure modules
│       ├── feature/                 # Feature modules where justified
│       ├── data/
│       ├── domain/
│       └── README.md
├── services/
│   ├── api/                         # Backend API and domain modules
│   │   ├── src/                     # Or app/ depending on selected framework
│   │   ├── tests/
│   │   ├── migrations/              # If migrations are owned by API service
│   │   └── README.md
│   └── worker/                      # Background job entry points and handlers
│       ├── src/
│       ├── tests/
│       └── README.md
├── packages/
│   ├── contracts/                   # OpenAPI, schemas, generated client contracts
│   ├── config/                      # Shared lint/format/TypeScript configuration
│   ├── design-tokens/               # Design token source of truth
│   └── ui/                           # Optional shared web UI package
├── database/
│   ├── migrations/                  # Ordered, immutable schema migrations
│   ├── seeds/                       # Non-production seed data only
│   ├── policies/                    # RLS or database security policies, if applicable
│   └── diagrams/                    # ERD and data dictionary
├── infrastructure/
│   ├── docker/                      # Local development containers
│   ├── deployment/                  # Environment deployment configuration
│   ├── ci/                          # CI scripts/configuration where not provider-native
│   └── monitoring/                  # Dashboards, alerts, health checks
├── scripts/                         # Repeatable developer and maintenance scripts
├── tests/
│   ├── integration/
│   ├── e2e/
│   ├── security/
│   ├── tenant-isolation/
│   └── fixtures/                    # Synthetic test fixtures only
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── decisions/                   # ADRs
│   ├── design/
│   ├── implementation/
│   ├── operations/
│   ├── security/
│   └── runbooks/
├── .github/                         # CI workflows, templates, CODEOWNERS
├── .env.example                     # Names and safe dummy examples only
├── .gitignore
├── .editorconfig
├── README.md
├── CONTRIBUTING.md
└── SECURITY.md
```

### 5.2 Folder ownership rules

- `apps/web` MUST contain web presentation and browser-safe code only. It MUST NOT contain privileged server secrets or backend domain logic.
- `apps/android` MUST contain Android presentation, device integration, secure local persistence, and API client code. Business rules that must be authoritative across clients belong in the backend.
- `services/api` owns authentication integration, authorization enforcement, domain use cases, API routes, persistence coordination, and synchronous business operations.
- `services/worker` owns asynchronous job execution and MUST call shared backend/domain services or a deliberate shared package. It MUST NOT maintain a second copy of business logic.
- `packages/contracts` owns API schemas and generated client types. Generated files MUST be reproducible from source contracts.
- `database/migrations` owns versioned schema evolution. Never edit an already-applied migration; add a forward migration.
- `infrastructure` owns deployment and runtime configuration, not application business logic.
- `docs/decisions` owns ADRs; `docs/operations` and `docs/runbooks` own operational procedures.
- Tests MUST be close to the module they test where practical, with cross-service tests under root `tests/`.

### 5.3 Frontend feature structure

Within `apps/web/src/features/<feature>/`, use a consistent structure as needed:

```text
features/<feature>/
├── api/                 # Feature API functions using shared API client
├── components/          # Feature-specific UI
├── hooks/               # Feature-specific hooks
├── schemas/             # Runtime validation schemas
├── types/               # Feature-only types
├── utils/               # Pure feature helpers
└── __tests__/           # Feature tests
```

Do not create empty folders for appearance. Add folders when code exists. Avoid a giant global `components/` directory containing domain-specific business logic.

## 6. Frontend implementation requirements

### 6.1 Application structure and routing

- Use Next.js App Router for new routes unless repository audit documents a justified existing alternative.
- Separate public, authenticated, organization-scoped, and restricted platform-admin route groups.
- Resolve the active organization on the server for protected routes and revalidate it for every API operation.
- Route guards are UX controls only; backend authorization remains mandatory.
- Use server components for data loading where appropriate; use client components only for actual browser interactivity.
- Do not expose privileged keys through `NEXT_PUBLIC_*` variables.
- Use route-level loading, error, and not-found boundaries where they improve resilience.
- Ensure direct URL navigation behaves correctly; do not rely on navigation from the home page to initialize required state.

### 6.2 Minimum web route inventory

The final route map MUST be reconciled with the v1.1 functional requirements and dashboard crawl. At minimum, plan for:

- Authentication: sign-in, invitation acceptance, password/session recovery as supported by identity provider.
- Organization onboarding and organization switcher.
- Main workspace dashboard.
- CRM: leads, contacts, accounts/customers, opportunities/deals, pipelines, activities, tasks.
- Record detail pages with ownership, timeline, notes, and permitted linked recordings.
- Calls/recordings: list, detail, processing lifecycle, transcript, AI insights, evidence, review/correction.
- Team and hierarchy management.
- Users, roles, permissions, and invitations.
- Reports and analytics.
- Integration/provider settings where authorized.
- Audit log and data governance controls.
- Restricted platform Super Admin area isolated from tenant admin navigation and permissions.

Do not render routes or actions the current user cannot access. A hidden button is not a substitute for server authorization.

### 6.3 Design system and Tailwind

- Tailwind CSS is mandatory for styling.
- Define semantic design tokens centrally; do not scatter raw hex values, spacing values, shadows, and radii across unrelated files.
- Use CSS variables for theme tokens and map them into Tailwind utilities/configuration as appropriate for the installed Tailwind major version.
- Establish consistent typography scale, spacing scale, content widths, breakpoints, border radii, shadows, focus rings, z-index layers, and motion durations.
- Provide light/dark behavior only if the design reference and product scope call for it; do not invent a second theme that diverges from the reference.
- Build accessible primitives for buttons, inputs, selects, dialogs, menus, tabs, tables, toasts, badges, cards, pagination, skeletons, and empty/error states.
- All interactive controls MUST have keyboard behavior, visible focus, accessible labels, and disabled/loading states.
- Responsive layouts MUST be tested at the viewports captured during dashboard crawling and at common narrow mobile/tablet/desktop widths.
- Avoid arbitrary one-off styling. Any intentional exception MUST be justified in the design token or component documentation.

### 6.4 Frontend state and data handling

- Server state MUST be fetched through the shared typed API client or a documented server-side data access boundary.
- Do not use global client state for server data that can be fetched/cached safely at the route or feature level.
- Cache keys MUST include organization and user authorization context where applicable; never reuse tenant-scoped data across tenants.
- Clear tenant-scoped caches and client state on organization switch, logout, membership revocation, or permission refresh.
- Handle stale data and concurrent updates with explicit refresh/conflict behavior.
- Do not optimistically show irreversible success before the server confirms the operation.
- Use pagination or cursor loading for potentially large datasets; do not fetch all tenant records by default.

### 6.5 UX states

Every data-driven screen MUST define:

- Initial loading state.
- Empty state with a relevant next action where permitted.
- Success state.
- Validation state.
- Permission-denied state.
- Network/offline state where relevant.
- Server/provider failure state with retry guidance where safe.
- Partial-data state where one widget fails but the rest of the screen can still render.

Charts MUST use real authorized API data. Any demo fixture MUST be visibly labelled and confined to development/test environments.

## 7. Backend and API implementation requirements

### 7.1 Backend layering

The backend MUST use clear layers regardless of selected framework:

1. **Transport:** route/controller, request/response serialization.
2. **Application:** use cases, transaction boundaries, orchestration.
3. **Domain:** entities, invariants, policies, domain services/events.
4. **Infrastructure:** database, object storage, queue, AI, email, telemetry adapters.

The backend framework remains an ADR decision if not already approved. The selected framework MUST support schema validation, typed API documentation, async I/O where needed, testability, secure auth integration, and background worker separation.

### 7.2 API conventions

- Publish an OpenAPI specification for all public application endpoints.
- Use a consistent version prefix such as `/api/v1`; do not change established routes without a compatibility/migration plan.
- Use JSON request/response bodies except for explicitly documented file-upload endpoints.
- Use stable resource identifiers; do not expose sequential IDs where they create avoidable enumeration risk.
- Use UTC timestamps in storage and API payloads; localize only at presentation boundaries.
- Use ISO 8601 timestamps and explicit timezone semantics.
- Paginate collection endpoints; define default and maximum page sizes.
- Filter and sort only by allowlisted fields.
- Validate all request bodies, query parameters, path identifiers, uploaded metadata, and provider webhook payloads.
- Return consistent error envelopes with machine-readable codes, safe messages, field errors, and correlation/request IDs.
- Never return stack traces, SQL details, secret values, or raw provider credentials to clients.
- Use correct HTTP status semantics and document them in OpenAPI.
- Apply rate limits to authentication, upload initialization, AI-triggering operations, exports, and other abuse-sensitive endpoints.

### 7.3 API error envelope

The exact schema may be adapted to the chosen framework, but it MUST contain the equivalent of:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request could not be processed.",
    "request_id": "opaque-correlation-id",
    "field_errors": []
  }
}
```

Messages shown to end users MUST be safe and actionable. Internal exception detail belongs in protected logs, not the response.

### 7.4 Idempotency and concurrency

- Mutating endpoints that can be retried by clients or network infrastructure MUST define idempotency behavior.
- Upload creation, job enqueue, AI processing, notifications, and external actions MUST use stable idempotency keys or deduplication records.
- Use optimistic concurrency/version fields for records where concurrent edits are plausible.
- Detect stale updates and return a conflict response with enough information for the client to refresh or reconcile.
- Use database uniqueness constraints as the final protection against duplicate business records where appropriate.

## 8. Data architecture and database requirements

### 8.1 Database decision

PostgreSQL is the recommended relational database baseline because the product requires transactional CRM relationships, constraints, filtering, and tenant-aware queries. The exact provider and tenancy enforcement model remain subject to an ADR unless already approved.

### 8.2 Data modelling rules

- Use normalized relational tables for core CRM and authorization data; denormalize only for measured read/reporting needs.
- Use UUID or another non-guessable stable identifier strategy consistently.
- Every tenant-owned table MUST have a non-null `organization_id` or a documented, enforceable ownership relationship.
- Add foreign keys, unique constraints, check constraints, and indexes for business invariants.
- Store money as integer minor units plus ISO currency code; never use floating point for financial values.
- Store timestamps in UTC; store the user's or organization's timezone separately when needed.
- Add `created_at`, `updated_at`, and actor/audit metadata where appropriate.
- Use soft deletion only where restoration, audit, or retention policy requires it; soft deletion is not a substitute for actual data deletion obligations.
- Define ownership and lifecycle semantics for every entity.
- Keep provider-specific raw payloads in controlled integration records, with redaction and retention rules.

### 8.3 Core logical entities

The schema MUST cover the v1.1 CRM and platform domains, including at least:

- `organizations`
- `users` or provider-linked identity references
- `organization_memberships`
- `roles`, `permissions`, `role_permissions`, and scoped assignments
- `teams` / organizational units and hierarchy relationships
- `invitations`
- `leads`
- `contacts`
- `accounts` / customers / companies
- `opportunities` / deals
- `pipelines` and `pipeline_stages`
- `activities`, `tasks`, notes, and interaction timeline entries
- `recordings` / recording assets and source metadata
- `recording_uploads` or upload sessions
- `processing_jobs` / job attempts
- `transcripts` and transcript segments
- `ai_analysis_runs`, prompts/model metadata, extracted insights, and evidence references
- `review_decisions` / corrections and version history
- `notifications` and delivery attempts
- `audit_events`
- `integration_connections` and provider event/webhook records
- `retention/deletion requests` and data lifecycle records

This list is a minimum logical coverage list, not an instruction to create a single enormous table. Split entities according to lifecycle and query patterns. Document the final ERD and data dictionary.

### 8.4 Tenant enforcement

Tenant isolation MUST be enforced in the trusted backend and preferably reinforced at the database layer where supported (for example, row-level security). If RLS is selected:

- Define the exact trusted mechanism used to set tenant context per transaction/request.
- Ensure connection pooling cannot leak tenant session state between requests.
- Ensure background jobs establish and clear tenant context safely.
- Test service-role/bypass paths separately.
- Never rely solely on a browser-supplied tenant claim.

If RLS is not selected, document the alternative enforcement mechanism, prove centralized query scoping, and include negative tenant tests for every resource family.

### 8.5 Migration discipline

- All schema changes MUST be version-controlled migrations.
- Migrations MUST be deterministic, ordered, reviewed, and safe to run in CI.
- Never modify an applied migration; add a forward migration.
- Destructive migrations require explicit backup/rollback planning and owner approval.
- Seed scripts MUST use synthetic data and MUST NOT contain real customer data or secrets.
- CI MUST test migrations against a clean database and an upgrade path from the supported prior schema.

## 9. Authentication, authorization, and session security

- Integrate the selected identity provider through a server-verified token/session boundary.
- Validate issuer, audience, signature, expiry, and relevant claims; never trust decoded-but-unverified JWT content.
- Resolve the current user and active organization membership server-side.
- Enforce RBAC and record/team scope on every protected operation.
- Deny by default.
- Separate tenant roles from platform Super Admin roles.
- Require stronger controls for platform support access and privileged configuration.
- Revoke or invalidate sessions according to membership suspension, password reset, role change, and account deactivation policy.
- Protect cookies with appropriate Secure, HttpOnly, SameSite, expiry, and CSRF controls for the chosen auth flow.
- Avoid storing long-lived sensitive tokens in browser local storage.
- Use Android secure storage backed by platform keystore capabilities for refresh/session material.
- Apply rate limits, abuse detection, and generic authentication error messages to reduce account enumeration.
- Audit invitation, role, permission, membership, and privileged support changes.

## 10. Recording intake and lifecycle implementation

### 10.1 P0 source support

P0 MUST implement authorized manual audio import/upload. Any automatic/device/telephony ingestion is capability-gated and must be validated for the exact device/provider, OS, permissions, policy, and legal context. The app MUST communicate the source type and known limitations.

### 10.2 Upload flow

1. Client requests an upload session with declared file metadata and intended organization/recording association.
2. Server authenticates and authorizes the user, validates tenant scope, and issues a short-lived upload authorization or controlled upload endpoint.
3. Client uploads to a private quarantine/staging location.
4. Server verifies object existence, size, checksum, file signature/MIME, allowed format, and upload ownership.
5. Server creates or finalizes the recording record idempotently.
6. Server enqueues validation/processing using an outbox or equivalent reliable handoff.
7. Client receives a durable recording identifier and lifecycle state.
8. Worker processes asynchronously; UI observes state through polling or authorized SSE.

### 10.3 File validation and security

- Allowlist supported formats and codecs; document the validated matrix.
- Enforce maximum upload size and duration through server-side validation.
- Do not trust filename extensions or client MIME headers.
- Generate storage object names server-side; do not use user filenames as storage paths.
- Keep recordings private by default.
- Use short-lived signed URLs only after authorization; do not expose permanent public URLs.
- Scan or sandbox files where feasible and proportionate; isolate media parsing from privileged processes.
- Record checksum, byte size, duration, codec, sample rate, channel count, source, uploader, timestamps, and validation result when available.
- Prevent path traversal, content-type confusion, decompression/resource exhaustion, and cross-tenant object access.
- Do not log audio content, transcript text, signed URLs, or secrets.

### 10.4 Lifecycle state machine

Implement a documented state machine aligned with Section 9 of the v1.1 baseline. At minimum, distinguish upload pending/in progress/completed, validation pending/valid/invalid, queued, processing, AI complete, awaiting review, reviewed/corrected, failed/retryable, failed/terminal, retention pending, and deleted. Use explicit transitions and transition guards. A job retry MUST NOT reset a completed review or overwrite a human correction.

### 10.5 Recovery

- Upload retries must be safe and deduplicated.
- Job attempts, error category, timestamps, retry count, and terminal state must be persisted.
- Apply bounded exponential backoff with jitter for transient failures.
- Do not retry permanent validation, permission, or unsupported-format failures automatically.
- Provide authorized manual retry for eligible failures.
- Use a dead-letter or terminal-failure state for exhausted jobs.
- Provide reconciliation for orphaned uploads, queued jobs without a worker result, and stale processing leases.
- A worker crash MUST NOT leave a recording permanently appearing as actively processing.

## 11. AI processing and governance

### 11.1 Provider abstraction

AI calls MUST go through a provider adapter that records provider, model identifier, model/version where available, prompt/template version, request metadata, usage/cost metadata where available, and outcome. Provider-specific SDK calls MUST NOT be spread throughout domain modules.

### 11.2 Pipeline

The pipeline SHOULD be implemented as independently observable stages:

1. Eligibility and consent/purpose check.
2. Audio validation and metadata extraction.
3. Optional audio normalization/preprocessing.
4. Transcription with language/dialect metadata where supported.
5. Transcript segmentation and timestamp alignment.
6. Summarization and structured extraction.
7. Evidence reference generation.
8. Quality/uncertainty evaluation.
9. Persistence of immutable model output/version.
10. Human review/correction where required.
11. Authorized downstream CRM suggestions/actions.

Each stage MUST have a durable status and error category. Partial completion must be visible and safely resumable.

### 11.3 Evidence and uncertainty

- Each material extracted claim SHOULD reference transcript segment(s) and timestamps where available.
- Distinguish verbatim evidence, model inference, and missing/unknown information.
- Never fabricate a customer commitment, objection, sentiment, competitor, amount, date, or next step when the source does not support it.
- Provide an explicit “unknown”, “not detected”, or “insufficient evidence” state rather than forcing a value.
- Confidence scores MUST be calibrated or labelled as model estimates; do not present them as objective truth without validation.
- Preserve original model output when a human corrects it. Store reviewer, timestamp, old value, new value, reason if supplied, and model run reference.
- A later AI rerun MUST NOT silently overwrite a human-approved value.

### 11.4 Human review and autonomy

- AI outputs are assistive by default.
- Consequential CRM changes, external messages, and commitments require permission and configured approval rules.
- AI must not make employment, disciplinary, hiring, or termination decisions.
- Coaching outputs must disclose recording coverage and insufficient evidence; missing recordings must not be treated as poor performance.
- Organizations must be able to disable an AI capability or model workflow where quality or policy requires it.
- Maintain an evaluation dataset made from authorized, de-identified or synthetic examples where feasible.
- Measure transcription and extraction quality by language, noise, device/source, and relevant segment; do not generalize from one language or device cohort.

### 11.5 Cost and abuse controls

- Apply per-tenant and global usage limits where required.
- Avoid duplicate inference through idempotency and cached completed results where legally and technically appropriate.
- Enforce maximum audio duration/size and bounded prompt/context size.
- Track provider usage and estimate cost without exposing secrets.
- Provide operational alerts for quota exhaustion, abnormal usage, repeated failures, and unexpected cost growth.
- Do not silently switch to a different model/provider if that changes privacy, quality, or cost characteristics; use an approved fallback policy.

## 12. CRM functional implementation rules

The CRM must preserve the v1.1 functional requirements for leads, contacts, accounts/customers, opportunities/deals, pipelines, activities, tasks, assignments, hierarchy, and timeline.

Cross-cutting rules:

- All CRM reads and writes are tenant-scoped and permission-checked server-side.
- Record ownership, assignment, team visibility, and audit semantics must be explicit.
- Validate relationship integrity (for example, a linked contact and opportunity must belong to the same organization).
- Prevent duplicate creation where a business key or deduplication policy exists; do not merge records automatically without a defined rule.
- Keep activity history and audit history distinct: business timeline entries are not a replacement for security audit events.
- Support search, filtering, sorting, pagination, and export permissions.
- Bulk actions must preview scope/count, enforce authorization, be rate-limited, and provide per-row results.
- Pipeline stage changes must preserve history and validate allowed transitions where configured.
- Tasks must support assignee, due date, status, priority, related record, and completion metadata according to the product requirements.
- Deletion, merge, reassignment, and ownership transfer must have explicit confirmation and audit behavior.

## 13. Background jobs, events, and real-time updates

### 13.1 Job model

Every asynchronous job MUST include or resolve:

- Unique job ID.
- Job type and version.
- Tenant/organization ID.
- Initiating actor or system actor.
- Target resource ID(s).
- Idempotency/deduplication key.
- Correlation/trace ID.
- Created, started, heartbeat, completed, and last-attempt timestamps as applicable.
- Attempt count, retry policy, and terminal failure category.

Jobs must be safe under at-least-once delivery. Do not assume exactly-once queue delivery.

### 13.2 Transaction-to-queue reliability

Use a transactional outbox or an equivalent reliable handoff where a database state change and queue publication must not diverge. Document how unpublished events are retried and how duplicate delivery is handled.

### 13.3 SSE or selected real-time mechanism

If SSE is selected:

- Authenticate the connection and authorize tenant/record scope before subscription.
- Send only minimal event metadata; clients fetch authorized detail through the API.
- Support reconnect using event IDs or an equivalent replay cursor where feasible.
- Handle expired sessions and revoked membership.
- Avoid unbounded in-memory per-connection state.
- Apply heartbeat, timeout, connection limits, and backpressure behavior.
- Do not broadcast tenant events to global channels without authorization filtering.

If SSE is not selected, document the alternative and its reconnect/authorization semantics.

## 14. Notifications and integrations

- Separate notification intent from provider delivery.
- Store delivery attempts and provider message IDs where available.
- Define retryability, deduplication, expiry, and user preferences.
- Email and push are separate channels; an email provider does not automatically satisfy push notification requirements.
- Do not send sensitive recording/transcript content in email or push payloads by default.
- Webhooks MUST be authenticated, signature-verified where supported, timestamp-checked, replay-protected, and idempotent.
- Store only the provider data needed for processing, reconciliation, and audit.
- External integrations MUST be disableable without corrupting core CRM records.
- Provider outages must produce visible pending/failed states and a recovery path.

## 15. Environment-driven configuration and secrets management

### 15.1 Absolute rule

**The application MUST be environment-driven. No environment-specific configuration or secret may be hardcoded in application source.** This applies to web, Android build configuration, API, workers, migrations, scripts, CI/CD, and infrastructure.

### 15.2 Configuration categories

Configuration MUST be classified as:

- Public client configuration (safe to expose, explicitly allowlisted).
- Server-only non-secret configuration.
- Server-only secrets/credentials.
- Build-time configuration.
- Runtime configuration.
- Per-tenant business configuration stored in the database, not environment variables.

### 15.3 Required environment files and behavior

- Provide `.env.example` at the repository root and service-specific examples where needed.
- Examples MUST contain variable names, descriptions, safe dummy values, and required/optional status; never real credentials.
- `.env`, `.env.local`, `.env.*.local`, key files, service account files, and production exports MUST be gitignored.
- Validate required environment variables at process startup with clear, non-secret error messages.
- Fail fast when a required production secret/configuration is missing; do not silently fall back to insecure defaults.
- Use separate configuration for `local`, `test`, `development`, `staging`, and `production` as applicable.
- Never make production code depend on a developer's local `.env` file being present in the deployment image.
- Do not bake secrets into Docker images, frontend bundles, source maps, APKs, or build artifacts.
- Use hosting-provider secret stores or a dedicated secret manager for deployed environments.
- Rotate credentials and document revocation/rotation procedures.

### 15.4 Variable naming

Use clear, namespaced variables, for example:

```dotenv
# Application
APP_ENV=local
APP_NAME=DialNest
APP_BASE_URL=http://localhost:3000
API_BASE_URL=http://localhost:8000
LOG_LEVEL=INFO

# Database (server only)
DATABASE_URL=postgresql://user:password@localhost:5432/dialnest

# Identity provider (public values must be explicitly reviewed)
AUTH_ISSUER_URL=
AUTH_PUBLIC_CLIENT_ID=
AUTH_SERVER_SECRET=

# Storage (server only)
STORAGE_ENDPOINT=
STORAGE_BUCKET_PRIVATE=dialnest-recordings
STORAGE_ACCESS_KEY_ID=
STORAGE_SECRET_ACCESS_KEY=

# AI provider (server only)
AI_PROVIDER=
AI_API_KEY=
AI_MODEL=
AI_REQUEST_TIMEOUT_SECONDS=60

# Queue / worker
REDIS_URL=
WORKER_CONCURRENCY=2

# Notifications
EMAIL_PROVIDER=
EMAIL_API_KEY=
PUSH_PROVIDER=

# Observability
ERROR_REPORTING_DSN=
OTEL_EXPORTER_ENDPOINT=
```

This is a naming example, not a claim that every provider or variable has been approved. Antigravity MUST adapt it to the selected providers and keep the example synchronized with actual code.

### 15.5 Frontend environment safety

- Only explicitly public values may use Next.js public environment prefixes.
- Never expose database URLs, service-role keys, AI provider keys, email API keys, storage secrets, signing secrets, or privileged auth tokens to browser code.
- Server components and route handlers must not serialize secret values into props or HTML.
- Review the production build output for accidental secret inclusion.

### 15.6 Android configuration

- Do not embed long-lived backend secrets in the APK.
- Public application identifiers and non-sensitive endpoints may be build-configured.
- Environment-specific endpoints must be selected through controlled build variants/configuration.
- Signing keys and upload credentials must remain outside source control and CI logs.
- Use secure storage for user session material; do not treat BuildConfig as a secret vault.

### 15.7 Configuration documentation

Maintain `docs/operations/ENVIRONMENT_VARIABLES.md` with variable name, owner service, purpose, required status, secret/public classification, where configured, rotation notes, and environments used. Every code change adding/removing a variable MUST update `.env.example` and this document.

## 16. Security, privacy, and compliance implementation

- Apply least privilege to users, services, database roles, storage, and provider credentials.
- Enforce TLS for network traffic and encryption at rest through the selected providers/platform.
- Validate and normalize untrusted inputs; protect against injection, XSS, CSRF, SSRF, path traversal, IDOR, and mass assignment.
- Use secure upload controls and private storage.
- Redact PII, tokens, credentials, transcript content, and signed URLs from logs by default.
- Keep an audit trail for access to recordings and sensitive transcript/AI details, not only edits.
- Define recording purpose, participant notice/consent responsibility, lawful basis, retention, and deletion policy with qualified review before pilot use.
- Employee permission to upload or access a recording is not equivalent to participant notice or consent.
- Support data subject/customer requests according to the approved policy, including deletion propagation to derived transcripts, embeddings, caches, exports, and backups as applicable.
- Define backup retention and explain any delayed physical erasure from immutable backups.
- Do not use real production recordings in development/test environments without explicit approval and controls.
- Perform dependency and secret scanning in CI; remediate critical/high findings before release or document a time-bounded approved exception.

## 17. Audit, observability, and operations

### 17.1 Audit events

Audit events MUST record, where applicable: actor, organization, action, resource type/ID, timestamp, outcome, request/correlation ID, source channel, and safe before/after metadata. Do not place full audio, transcript bodies, credentials, or unnecessary PII in audit payloads. Audit records must be protected from ordinary tenant users altering or deleting them.

### 17.2 Application telemetry

Provide:

- Structured logs with consistent fields.
- Request/correlation IDs propagated through API, queue, worker, and provider calls.
- Metrics for API latency/error rate, job queue depth/age, processing duration, upload failures, provider errors, retry counts, AI usage, and notification delivery.
- Health/readiness checks that distinguish process health from dependency health.
- Error reporting with redaction and environment separation.
- Alerts for sustained failures, queue backlog, provider quota exhaustion, storage capacity, and abnormal cost/usage where available.

### 17.3 Operational dashboards

At minimum, authorized operators need visibility into service health, failed jobs, stale jobs, processing throughput, upload failures, provider errors, queue backlog, and recent deployment status. Tenant managers see only tenant-scoped business/processing information, not platform-wide operational data.

### 17.4 Runbooks

Create runbooks for: failed upload, stuck recording, exhausted AI retries, provider outage, queue outage, database outage, suspected tenant data leak, credential rotation, data deletion request, backup restore, and rollback.

## 18. Testing and quality strategy

### 18.1 Required test layers

- Static analysis, formatting, lint, and type checking.
- Unit tests for domain rules, validation, permission evaluation, state transitions, and utilities.
- API integration tests against a disposable test database and mocked provider adapters.
- Database migration and constraint tests.
- Tenant isolation negative tests.
- Security tests for IDOR, role escalation, session expiry, upload abuse, webhook replay, and secret exposure.
- Worker tests for retries, idempotency, duplicate delivery, crash recovery, and terminal failure.
- Web component and route tests.
- Browser E2E tests for critical user journeys.
- Android tests for core flows, secure storage, upload interruption/retry, and supported-device behavior.
- AI evaluation tests for transcription/extraction quality and evidence correctness using authorized, synthetic, or de-identified test data.

### 18.2 Minimum P0 end-to-end scenarios

Retain and implement every scenario in Appendix B of the v1.1 baseline. Additionally verify:

1. A user with no active membership cannot call a tenant API even if the browser route is accessible.
2. Changing a tenant ID in a request cannot expose or modify another tenant's data.
3. Switching organizations clears prior tenant data from client caches and event streams.
4. An unauthorized user cannot obtain a recording URL by guessing its ID.
5. Repeating an upload-finalization request does not create duplicate recording records/jobs.
6. Replaying a provider webhook does not duplicate a business action.
7. A worker crash and restart safely resumes or marks work recoverable.
8. A human correction remains intact after a subsequent AI rerun.
9. A missing required production environment variable prevents unsafe startup.
10. No secret is present in frontend bundles, APKs, logs, test reports, or repository history.

### 18.3 Test data policy

Use synthetic tenants, users, customers, calls, transcripts, and recordings. Never commit customer PII, actual phone recordings, tokens, production database snapshots, or personal contact lists. Fixtures must include multiple tenants and different role/scope combinations to expose authorization defects.

### 18.4 Definition of Done

A requirement is done only when:

- Requirement ID is mapped to code and tests.
- Acceptance criteria pass.
- Authorization and tenant scope are tested server-side.
- Loading, empty, validation, error, and recovery states are implemented where relevant.
- Logging/audit requirements are met without leaking sensitive content.
- Accessibility and responsive checks pass for UI changes.
- Migrations and environment docs are updated where applicable.
- Lint, type-check, unit, integration, and relevant E2E/security tests pass.
- Documentation and traceability status are updated.
- Known limitations are recorded and not hidden.

## 19. CI/CD, deployment, and release engineering

- CI MUST run formatting/lint, type checks, unit tests, build, migration validation, dependency/security scans, and relevant integration tests.
- Protect main/release branches and require review for security-sensitive changes where repository settings permit.
- Build artifacts MUST be reproducible from a commit and lockfiles.
- Keep environment secrets in CI/deployment secret stores, never workflow YAML or repository variables that are public.
- Separate local/test/staging/production environments and databases/storage buckets.
- Use backward-compatible database changes where possible: expand, deploy compatible code, migrate/backfill, then contract in a later release.
- Production migration and rollback plans MUST be documented.
- Deploy API and worker compatibility deliberately; avoid deploying a worker that cannot process queued job versions.
- Provide health checks and a rollback procedure.
- Free-tier hosting limitations (sleeping instances, limited build minutes, storage, bandwidth, concurrency, queue durability, quotas) MUST be documented and tested. Do not call a sleeping hobby deployment production-ready without qualification.
- Backups and restore drills are required before real customer data is accepted.

## 20. Phased implementation roadmap and gates

Antigravity MUST implement in the phases below. It MUST NOT skip a phase gate merely because a UI screenshot looks complete. Phase order can be adjusted only with a documented dependency reason and owner approval.

### Phase 0 — Repository audit, reference discovery, and decisions

**Objectives**
- Understand the existing codebase and dashboard reference.
- Resolve architecture blockers and establish delivery controls.

**Deliverables**
- Repository audit and existing-functionality inventory.
- Dashboard reference audit, screen map, design tokens, and component inventory (after owner runs crawl command).
- ADRs for backend, Android, database/tenant enforcement, auth, storage, AI, queue, real-time, notifications, hosting, and observability, with unresolved decisions explicitly marked.
- Requirement traceability matrix and implementation plan.
- Threat model outline and data classification.

**Exit gate**
- No destructive repository changes are pending.
- Confirmed versus proposed decisions are clearly separated.
- P0 scope, module boundaries, environment strategy, and test strategy are understood.
- Critical external blockers are recorded with owners.

### Phase 1 — Repository foundation and developer environment

**Objectives**
- Establish clean project structure, repeatable local development, and quality gates.

**Deliverables**
- Monorepo structure aligned to Section 5.
- Next.js + TypeScript + Tailwind application scaffold.
- Backend API scaffold using approved/provisional framework.
- Worker scaffold and health/readiness endpoints.
- Shared API contracts/OpenAPI baseline.
- `.env.example`, configuration validation, `.gitignore`, formatter, linter, type checks, test runners, CI workflow.
- Local development instructions and safe synthetic seed data.

**Exit gate**
- Fresh clone can be configured from documented steps.
- Web, API, and worker start independently with validated environment configuration.
- No secrets are committed or exposed in build output.
- CI passes on a clean branch.

### Phase 2 — Identity, organization, RBAC, and tenant isolation

**Objectives**
- Build the security foundation before business records.

**Deliverables**
- Authentication integration and session lifecycle.
- Organization and membership lifecycle.
- Roles, permission catalogue, team/hierarchy scope.
- Active organization selection and server-side tenant context.
- Audit events for privileged changes.
- Database policies/centralized tenant repository enforcement.
- Tenant isolation test suite.

**Exit gate**
- Cross-tenant negative tests pass for every implemented resource.
- Inactive/revoked memberships are denied.
- Platform Super Admin is isolated from tenant roles.
- Permission checks are enforced server-side.

### Phase 3 — Core CRM and web management workspace

**Objectives**
- Deliver useful CRM functionality with real persistence and permission behavior.

**Deliverables**
- Leads, contacts, accounts/customers, opportunities/deals, pipelines/stages, activities, tasks, ownership, assignment, and timelines.
- Web route and component implementation using Next.js, TypeScript, and Tailwind.
- Search/filter/sort/pagination and record details.
- Manager/team views within authorized scope.
- CRUD validation, audit behavior, bulk operation controls where P0.
- API contracts and integration tests.

**Exit gate**
- Core CRM flows work end-to-end against the real database/API.
- No placeholder records or fake success paths.
- Role/scope tests pass for each entity.
- Responsive/accessibility checks pass for core screens.

### Phase 4 — Android employee application and authorized upload

**Objectives**
- Enable employee work and reliable recording intake.

**Deliverables**
- Approved Android stack and architecture.
- Authentication/session handling and organization context.
- Assigned CRM records/tasks and permitted activity updates.
- Authorized manual audio import.
- Secure upload flow, progress, retry, metadata, validation, and processing status.
- Device/source capability documentation; no universal recording claim.

**Exit gate**
- Android employee workflows pass on the supported device/OS matrix.
- Interrupted uploads recover safely and deduplicate.
- No secret is embedded in APK.
- Recording access and upload authorization are tested.

### Phase 5 — Recording lifecycle, worker reliability, and AI intelligence

**Objectives**
- Process valid recordings asynchronously and produce trustworthy, reviewable outputs.

**Deliverables**
- Recording lifecycle state machine.
- Durable job model, idempotency, retries, dead-letter/terminal states, reconciliation.
- AI provider adapter and approved model configuration.
- Transcription, summaries, structured extraction, evidence/timestamp references, uncertainty.
- AI run/version history and human correction workflow.
- Usage/cost monitoring and quality evaluation dataset.

**Exit gate**
- Recording-to-transcript-to-insight path works end-to-end for validated pilot audio.
- Failures are visible and recoverable.
- Evidence references resolve to source transcript segments.
- Human corrections survive reruns.
- Quality thresholds for pilot languages are measured and approved; no unsupported language-quality claims.

### Phase 6 — Dashboards, analytics, notifications, and operational visibility

**Objectives**
- Provide useful management visibility and close the processing feedback loop.

**Deliverables**
- Basic CRM and call intelligence dashboards based on real data.
- Scoped team reporting and definitions for metrics.
- Processing/operational status views.
- Email and/or push integrations only as approved.
- SSE or selected real-time status delivery with authorization and reconnect behavior.
- Audit log views and operational dashboards.

**Exit gate**
- Metrics are defined and tenant-scoped.
- No hardcoded dashboard values.
- Notification retries/deduplication and opt-out/preferences work as specified.
- Real-time updates cannot leak cross-tenant data.

### Phase 7 — Security hardening, pilot readiness, and release

**Objectives**
- Validate the system as a coherent pilot release.

**Deliverables**
- Full regression, security, tenant-isolation, reliability, and AI quality reports.
- Threat model review and remediation.
- Backup/restore verification.
- Retention/deletion workflow and operational runbooks.
- Deployment topology, monitoring, alerting, rollback, and incident process.
- Pilot onboarding, support, limitations, and known-issues documentation.

**Exit gate**
- All P0 requirements are Verified or explicitly owner-deferred with rationale and risk acceptance.
- No unresolved critical security defect.
- Backup restore has been tested.
- Recording privacy/consent policy and pilot operating process have qualified review.
- AI quality and supported device/source matrix are documented.
- Product owner signs off pilot scope and limitations.

### Phase 8 — P1/P2 expansion

Implement P1 and P2 only after P0 pilot evidence. Reassess product demand, operational capacity, security, AI quality, and cost before expanding workflows, vertical templates, integrations, forecasting, or autonomy.

## 21. Requirements traceability and progress reporting

Create `docs/implementation/REQUIREMENTS_TRACEABILITY.md` with columns:

| Requirement ID | Requirement summary | Priority | Module | Design/ADR | Test(s) | Status | Evidence / blocker |
|---|---|---|---|---|---|---|---|

Use the status vocabulary: `Not Started`, `Designed`, `In Progress`, `Implemented`, `Verified`, `Deferred`, `Blocked`, `Rejected`. `Verified` requires executed test evidence. Every P0 requirement from the preserved v1.1 section and appendices MUST appear in the matrix.

At the end of each phase, Antigravity MUST report:

- Phase and exit-gate checklist.
- Requirements implemented and IDs.
- Files/folders created or changed.
- Database migrations and API endpoints added.
- Tests executed with exact commands and pass/fail counts.
- Screens/routes verified (for UI work).
- Security/tenant isolation checks performed.
- Environment variables added/changed.
- Known issues, assumptions, and external blockers.
- Exact next phase and its dependencies.

## 22. Agent prompts and repository documentation

Antigravity MUST create and maintain:

- `README.md` — product overview, architecture summary, quick start, services, scripts, troubleshooting.
- `CONTRIBUTING.md` — branching, coding conventions, tests, PR checklist.
- `SECURITY.md` — vulnerability reporting and security expectations.
- `docs/architecture/SYSTEM_OVERVIEW.md` — components, boundaries, flows.
- `docs/architecture/DATA_MODEL.md` — ERD, entity ownership, tenant rules.
- `docs/architecture/RECORDING_PIPELINE.md` — states, sequence, retry/recovery.
- `docs/architecture/AI_PIPELINE.md` — stages, provider abstraction, evidence, evaluation.
- `docs/api/OPENAPI.md` or generated OpenAPI artifact — API contracts.
- `docs/operations/ENVIRONMENT_VARIABLES.md` — configuration catalogue.
- `docs/operations/DEPLOYMENT.md` — environment and deployment instructions.
- `docs/operations/BACKUP_RESTORE.md` — backup and restore process.
- `docs/runbooks/*` — incident and operational procedures.
- `docs/decisions/ADR-*.md` — all material architecture decisions.

## 23. Final acceptance checklist for the one-shot build

The build is not accepted merely because Antigravity finishes generating files. The final acceptance review MUST confirm:

- [ ] Complete v1.1 P0 requirements are mapped and implemented or formally deferred.
- [ ] Next.js + TypeScript + Tailwind are used for the web frontend.
- [ ] Repository is organized by clear app/service/package/infrastructure/test/docs responsibilities.
- [ ] Existing working code was audited and preserved unless changes were justified.
- [ ] Environment-driven configuration is enforced across all services.
- [ ] `.env.example` is accurate and contains no real secrets.
- [ ] Secret scanning/build inspection finds no exposed credentials.
- [ ] API contracts and migrations are version-controlled.
- [ ] Server-side authentication, RBAC, and tenant isolation are enforced.
- [ ] CRM data is persistent and real; no production mock data paths remain.
- [ ] Android recording claims match tested device capabilities and authorized sources.
- [ ] Recording uploads are private, validated, idempotent, and recoverable.
- [ ] AI outputs are evidence-linked, versioned, uncertainty-aware, and reviewable.
- [ ] Human corrections are not silently overwritten.
- [ ] Background jobs have bounded retries, idempotency, and terminal failure handling.
- [ ] Dashboards use real authorized data and defined metric semantics.
- [ ] Audit, logs, metrics, alerts, backups, restore, and runbooks exist.
- [ ] CI checks pass and relevant E2E/security tests are executed.
- [ ] No critical/high security issue remains without explicit approved exception.
- [ ] Free-tier limitations and operating costs are documented honestly.
- [ ] Pilot privacy/consent, retention, and supported-language/device policies are reviewed.
- [ ] Product owner signs off the release and documented limitations.

---

# PART II — PRESERVED PRODUCT REQUIREMENTS BASELINE

The following section is the complete DialNest SRS v1.1 Consolidated Final Baseline, retained as the authoritative source for product requirements, priorities, roles, tenant isolation, web, Android, CRM, recording, AI, integrations, security, NFRs, testing, open decisions, traceability, and acceptance scenarios.

---

# DialNest — Software Requirements Specification (SRS)

**Document ID:** MAT-SRS-001  
**Version:** 1.1 — Consolidated Final Baseline  
**Date:** 8 December 2026  
**Status:** Consolidated requirements baseline for product-owner review, technical design, and implementation planning  
**Product:** DialNest — Universal CRM and AI Call Intelligence Platform

---

## Document Control

| Field | Value |
|---|---|
| Document title | DialNest Software Requirements Specification |
| Document ID | MAT-SRS-001 |
| Version | 1.1 |
| Status | Consolidated baseline |
| Product owner | DialNest product team |
| Primary audience | Product, engineering, QA, security, operations, pilot customers |
| Frontend decision | Next.js with TypeScript — confirmed |
| Other technology decisions | Open unless explicitly identified in this document |

### Revision history

| Version | Date | Description |
|---|---|---|
| 1.0 | 8 December 2026 | Initial DialNest requirements baseline |
| 1.1 | 8 December 2026 | Consolidated improvements covering CRM foundations, Android recording workflows, AI governance, tenant isolation, reliability, testing, and operational readiness |

### Requirement conventions

- **MUST**: mandatory for the stated release or capability.
- **SHOULD**: expected unless a documented and approved reason exists.
- **MAY**: optional capability.
- **P0**: required for the initial pilot/release.
- **P1**: important follow-on capability.
- **P2**: later enhancement.
- Each requirement has a stable identifier to support design, implementation, testing, and change traceability.
- Requirements are technology-neutral unless a technology decision is explicitly marked as confirmed.

---

# 1. Introduction

## 1.1 Purpose

This Software Requirements Specification defines the functional and non-functional requirements for DialNest, a multi-tenant, multi-industry Customer Relationship Management (CRM) platform with AI-powered call intelligence.

It establishes a common requirements baseline for product discovery, architecture, implementation, verification, security review, and pilot readiness. It is intended to reduce ambiguity between product expectations and engineering implementation.

## 1.2 Product vision

DialNest aims to provide organizations with a configurable CRM foundation that can support different industries without creating a separate application for every industry. Its primary differentiator is the combination of complete CRM workflows with AI-assisted analysis of customer conversations and calls.

The platform will provide:
- A shared CRM foundation for customers, leads, accounts, opportunities, activities, and tasks.
- Configurable terminology, fields, pipelines, workflows, and organization structures.
- An employee-facing Android experience.
- A web-based management and administration experience.
- Call recording intake and lifecycle management.
- AI-assisted transcription, summaries, extraction, evaluation, and recommendations.
- Reporting and operational visibility for managers and administrators.
- Strong tenant isolation and organization-scoped access control.

## 1.3 Scope

This SRS covers the product capabilities, system boundaries, user roles, functional requirements, quality attributes, security expectations, data requirements, integration boundaries, and release criteria.

It does not constitute a detailed technical design. Detailed implementation decisions are to be documented in a Technical Design Document (TDD) after the open architecture decisions in this SRS are resolved.

## 1.4 Intended audience

- Product owner and product managers
- UX/UI designers
- Frontend and Android engineers
- Backend and platform engineers
- AI/ML engineers
- QA and automation engineers
- Security and privacy reviewers
- DevOps/SRE and support teams
- Pilot organizations and designated stakeholders

## 1.5 Product principles

1. **Universal foundation, configurable experience:** common CRM concepts should be reusable while industry-specific differences are configurable.
2. **Tenant isolation by design:** every tenant-owned record and operation must be scoped to the correct organization.
3. **AI as an assistant:** AI output must be reviewable, correctable, and traceable; it must not silently replace human judgment in consequential workflows.
4. **Evidence over unsupported confidence:** AI-generated claims should link to source call evidence where possible and communicate uncertainty.
5. **Mobile employee experience:** employees should be able to complete core assigned work from Android.
6. **Web management experience:** managers and administrators should have a comprehensive web workspace.
7. **Resilient ingestion:** recording upload and processing must tolerate intermittent connectivity, retries, and partial failures.
8. **Operational transparency:** failures, processing states, costs, and quality must be observable.
9. **Privacy and lawful use:** recording, transcription, retention, and AI processing must be designed around applicable legal and contractual obligations.
10. **Incremental extensibility:** the initial release should avoid premature microservice complexity while preserving clear module boundaries.

---

# 2. Product Overview

## 2.1 Product description

DialNest is a multi-tenant CRM and AI call intelligence platform. Organizations use it to manage customer relationships and work pipelines, capture or import authorized call recordings, derive structured insights from conversations, and use those insights to improve follow-up and operational decisions.

## 2.2 Target customers

The product is intended for organizations in multiple industries where customer interactions, leads, sales pipelines, service conversations, or employee-customer calls are important.

The initial pilot must validate the shared platform against a small number of representative industries. DialNest MUST NOT claim that every industry workflow is supported merely because the data model is configurable.

## 2.3 Product surfaces

| Surface | Primary users | Purpose | Priority |
|---|---|---|---|
| Web application | Owners, admins, managers, supervisors | Organization setup, CRM management, analytics, configuration, review | P0 |
| Android application | Employees and field/sales/service staff | Assigned work, customer records, call-related workflows, recording upload | P0 |
| Super Admin workspace | Restricted DialNest internal operators | Platform-level support and tenant operations | P0, restricted |
| Background processing | System services | Recording processing, AI tasks, notifications, retries | P0 |

## 2.4 System boundary

DialNest is responsible for its application workflows, authorization, CRM data, recording lifecycle, AI orchestration, auditability, and operational monitoring.

External systems may provide identity, telephony, storage, AI inference, messaging, analytics, or other integrations. Their use is subject to explicit architecture and vendor decisions.

---

# 3. Release Scope and Priorities

## 3.1 P0 — Initial pilot baseline

The initial pilot MUST include:

- Tenant and organization creation.
- User authentication and organization membership.
- Role- and permission-based authorization.
- Configurable organization hierarchy sufficient for pilot organizations.
- Web management application.
- Android employee application.
- Core CRM entities and workflows.
- Lead, contact, account/customer, opportunity/deal, activity, and task management.
- Recording import and upload lifecycle.
- Recording processing status and failure visibility.
- AI call transcription and core call intelligence, subject to provider and language validation.
- Human review and correction of AI outputs.
- Basic dashboards and operational reports.
- Audit events for security-sensitive and business-critical actions.
- Tenant isolation tests.
- Data retention and deletion controls.
- Background job retries and idempotency.
- Basic observability, error reporting, and support tooling.

## 3.2 P1 — Follow-on capabilities

- Advanced workflow automation.
- More configurable industry-specific modules.
- Advanced sales and service analytics.
- Coaching scorecards and configurable evaluation rubrics.
- Advanced custom fields and validation rules.
- More integration connectors.
- Enhanced bulk import/export and migration tools.
- Advanced notification preferences.
- Additional language and dialect quality improvements.
- More granular manager coaching and team comparisons.

## 3.3 P2 — Later enhancements

- Advanced predictive insights.
- Sophisticated forecasting.
- Advanced AI-assisted workflow suggestions.
- Expanded marketplace or partner integrations.
- Additional mobile platform support.
- Advanced cross-channel customer interaction intelligence.
- More extensive configurable industry templates.

## 3.4 Explicit exclusions from P0

Unless separately approved, the initial release does not promise:

- Universal automatic SIM call recording on every Android device.
- Automatic recording of every call regardless of device, OS, dialer, carrier, or regional restrictions.
- An iOS employee application.
- Autonomous AI actions that change customer records or send customer communications without configured authorization and human control.
- AI-only employee performance, disciplinary, hiring, or termination decisions.
- A fully bespoke application for every industry.
- A microservices architecture as a requirement.
- A particular database, backend framework, cloud provider, queue, AI vendor, or authentication vendor not explicitly approved in the decision register.

---

# 4. Users, Roles, and Permissions

## 4.1 User categories

| Role | Description |
|---|---|
| Organization Owner | Owns the tenant relationship and has the highest organization-level authority |
| Organization Admin | Manages organization configuration, users, roles, and operational settings |
| Manager | Oversees a team, pipeline, assignments, and team performance |
| Supervisor | Reviews work and call intelligence within an assigned scope |
| Employee | Manages assigned customers, leads, tasks, and permitted call workflows |
| Read-only/Auditor | Views permitted records and reports without modifying business data |
| DialNest Super Admin | Restricted internal platform operator with platform-level capabilities |

Role names may be configurable in the future, but permission semantics MUST remain explicit and testable.

## 4.2 Authorization requirements

| ID | Priority | Requirement |
|---|---|---|
| AUTH-001 | P0 | The system MUST authenticate users before granting access to protected application resources. |
| AUTH-002 | P0 | The system MUST authorize each protected action using the user's effective permissions and organization context. |
| AUTH-003 | P0 | A user MUST only access organizations for which they have an active membership or an explicitly authorized platform-level support grant. |
| AUTH-004 | P0 | Organization roles MUST be scoped to an organization and MUST NOT implicitly grant access to another tenant. |
| AUTH-005 | P0 | The system MUST support role-based permissions for create, read, update, delete, assign, export, configure, and review actions where applicable. |
| AUTH-006 | P0 | The system MUST support record-level or team-level scope restrictions for employee and manager access. |
| AUTH-007 | P0 | The system MUST deny access by default when authorization context is missing, invalid, or ambiguous. |
| AUTH-008 | P0 | Permission changes MUST take effect within a defined session/token invalidation policy. |
| AUTH-009 | P0 | Sensitive administrative actions MUST be auditable. |
| AUTH-010 | P0 | DialNest Super Admin access MUST be separate from ordinary tenant roles and protected by stronger operational controls. |
| AUTH-011 | P0 | Support access to tenant data MUST be purpose-limited, authorized, time-bounded where feasible, and audited. |
| AUTH-012 | P1 | The system SHOULD support custom role definitions using a permission catalogue. |

## 4.3 Minimum permission domains

The permission model SHOULD distinguish at least:

- Organization settings
- User and membership management
- Role and permission management
- CRM records
- Pipeline and stage configuration
- Task and activity management
- Recording access
- AI output review and correction
- Analytics and reports
- Data import and export
- Integration configuration
- Audit log access
- Billing and subscription administration, if introduced
- Platform support operations

## 4.4 Multi-organization membership

A user MAY belong to more than one organization. The active organization context MUST be explicit and MUST be validated on every request. Switching organizations MUST NOT cause data from the previous organization to remain accessible through cached state or stale authorization.

---

# 5. Organization, Hierarchy, and Onboarding

## 5.1 Organization model

An organization represents a tenant boundary. Organization-owned data MUST be associated with exactly one tenant unless a documented global reference-data exception exists.

## 5.2 Hierarchy

The platform MUST support an organization hierarchy suitable for teams, departments, branches, regions, or reporting lines. The hierarchy MUST be configurable enough to support different pilot organizations without requiring code changes for every structural variation.

## 5.3 Requirements

| ID | Priority | Requirement |
|---|---|---|
| ORG-001 | P0 | An authorized owner or platform workflow MUST be able to create an organization. |
| ORG-002 | P0 | Each organization MUST have a stable unique identifier. |
| ORG-003 | P0 | The system MUST store organization status and lifecycle state. |
| ORG-004 | P0 | An organization admin MUST be able to invite or onboard users. |
| ORG-005 | P0 | User membership MUST include organization, role, status, and relevant scope assignments. |
| ORG-006 | P0 | The system MUST support activation, suspension, and deactivation of memberships. |
| ORG-007 | P0 | The system MUST prevent inactive or suspended memberships from accessing tenant resources. |
| ORG-008 | P0 | The system MUST support a configurable hierarchy of teams or equivalent organizational units. |
| ORG-009 | P0 | Managers MUST only view subordinate or assigned team data within their granted scope. |
| ORG-010 | P1 | The system SHOULD support bulk onboarding and membership updates. |
| ORG-011 | P1 | The system SHOULD support hierarchy changes without corrupting historical ownership or audit records. |

## 5.4 Onboarding

Onboarding SHOULD collect only information necessary for account setup, organization membership, and required workflows. The system MUST validate invitations, prevent unauthorized membership creation, and provide a clear state for pending, accepted, expired, revoked, and completed invitations.

---

# 6. Tenant Isolation and Data Access

## 6.1 Core rule

Tenant isolation is a mandatory security property, not merely a user-interface filter. Every tenant-owned operation MUST be scoped and verified at the server or trusted data-access layer.

## 6.2 Requirements

| ID | Priority | Requirement |
|---|---|---|
| TEN-001 | P0 | Every tenant-owned record MUST contain or be unambiguously associated with an organization identifier. |
| TEN-002 | P0 | Every API request accessing tenant data MUST resolve and validate an authorized organization context. |
| TEN-003 | P0 | The server MUST NOT trust a client-supplied organization identifier without membership and permission validation. |
| TEN-004 | P0 | Database queries MUST enforce tenant scope through a centralized and testable data-access policy. |
| TEN-005 | P0 | Background jobs MUST carry an explicit tenant context and MUST validate it before reading or writing tenant data. |
| TEN-006 | P0 | File and recording storage paths or access policies MUST prevent cross-tenant access. |
| TEN-007 | P0 | Search, analytics, exports, caches, and notifications MUST preserve tenant boundaries. |
| TEN-008 | P0 | Real-time subscriptions or event streams MUST authorize tenant and record scope before delivering data. |
| TEN-009 | P0 | Tenant identifiers MUST be included in audit and operational events where appropriate. |
| TEN-010 | P0 | Automated tests MUST attempt cross-tenant access for all major resource categories. |
| TEN-011 | P0 | A missing tenant context MUST result in denial, not fallback to a default organization. |
| TEN-012 | P1 | The system SHOULD support documented platform-level aggregate operations without exposing tenant records unnecessarily. |

## 6.3 Tenant isolation test cases

At minimum, tests MUST verify that:
- A user from Tenant A cannot read, update, delete, export, or infer records belonging to Tenant B.
- A manipulated record ID does not bypass tenant scope.
- A background job cannot process a recording under the wrong tenant.
- A signed file URL cannot be used to access another tenant's file.
- Search and analytics do not return cross-tenant results.
- Cached responses are not reused across organizations.
- Notifications are not delivered to users outside the authorized tenant and scope.

---

# 7. Web Application

## 7.1 Overview

The web application is the primary management workspace for owners, admins, managers, and supervisors. It MUST provide responsive layouts appropriate for supported desktop and tablet viewports.

## 7.2 Confirmed frontend decision

**Next.js with TypeScript is the confirmed frontend framework.** This is the only confirmed application-stack decision in this SRS. The specific rendering strategy, component library, state-management approach, and hosting arrangement remain design decisions.

## 7.3 Requirements

| ID | Priority | Requirement |
|---|---|---|
| WEB-001 | P0 | The web application MUST provide authenticated access to authorized organization users. |
| WEB-002 | P0 | The application MUST clearly display the active organization context. |
| WEB-003 | P0 | Users MUST only see navigation items and actions permitted by their effective permissions. |
| WEB-004 | P0 | The application MUST provide CRM record list, detail, create, and edit workflows according to permissions. |
| WEB-005 | P0 | Managers MUST be able to view assigned team work and permitted performance summaries. |
| WEB-006 | P0 | Authorized users MUST be able to review recording processing status and AI outputs. |
| WEB-007 | P0 | The application MUST communicate loading, empty, success, validation, and error states. |
| WEB-008 | P0 | Destructive or irreversible actions MUST require confirmation and appropriate authorization. |
| WEB-009 | P0 | Forms MUST validate required fields and communicate actionable validation errors. |
| WEB-010 | P0 | The application MUST avoid exposing secrets or privileged configuration to the browser. |
| WEB-011 | P1 | The application SHOULD support configurable dashboard widgets and saved views. |
| WEB-012 | P1 | The application SHOULD support accessible keyboard navigation and screen-reader semantics. |

---

# 8. Android Employee Application

## 8.1 Overview

The Android application is the employee-facing workspace for daily CRM activity, assignments, customer information, and authorized recording workflows.

## 8.2 Recording platform limitation

DialNest MUST NOT promise universal automatic SIM call recording. Android recording availability depends on OS version, device manufacturer, dialer, carrier, permissions, regional restrictions, and applicable law. The P0 baseline MUST support an authorized manual audio import/upload path. Any device-specific recording integration MUST be separately validated and clearly disclosed.

## 8.3 Requirements

| ID | Priority | Requirement |
|---|---|---|
| AND-001 | P0 | Employees MUST be able to authenticate and access only their authorized organization context. |
| AND-002 | P0 | Employees MUST be able to view assigned leads, customers, opportunities, and tasks within their scope. |
| AND-003 | P0 | Employees MUST be able to view permitted customer details and interaction history. |
| AND-004 | P0 | Employees MUST be able to create and update permitted CRM activities. |
| AND-005 | P0 | Employees MUST be able to view task due dates, status, and relevant customer context. |
| AND-006 | P0 | The application MUST provide an authorized recording import/upload workflow. |
| AND-007 | P0 | The application MUST display upload progress and recording processing status. |
| AND-008 | P0 | Interrupted uploads MUST be recoverable or safely restartable without creating uncontrolled duplicates. |
| AND-009 | P0 | The application MUST communicate unsupported recording sources or file formats. |
| AND-010 | P0 | The application MUST NOT imply that a call was recorded when no valid recording is available. |
| AND-011 | P0 | The application MUST protect locally stored authentication material and sensitive cached data. |
| AND-012 | P0 | Logout and membership revocation MUST prevent subsequent access to protected application data. |
| AND-013 | P1 | The application SHOULD support limited offline access to explicitly approved cached data. |
| AND-014 | P1 | The application SHOULD synchronize offline changes with conflict detection and clear user feedback. |
| AND-015 | P1 | The application SHOULD support push notifications for authorized assignments and processing events. |

## 8.4 Mobile usability

The application SHOULD minimize repeated data entry, provide clear connectivity feedback, support retry after transient failures, and avoid blocking an employee's workflow while a long-running upload or AI task is processing.

---

# 9. Recording Intake and Processing Lifecycle

## 9.1 Overview

DialNest MUST manage recordings as governed business data with an explicit lifecycle. A recording's upload state, processing state, AI state, review state, and retention state MUST be distinguishable.

## 9.2 Supported intake

P0 MUST support authorized manual audio import from the Android application or another approved upload interface. Additional telephony or device integrations are P1/P2 unless separately approved.

## 9.3 Recording lifecycle

A recording lifecycle SHOULD include states equivalent to:

1. Selected or created locally
2. Upload pending
3. Uploading
4. Uploaded
5. Validation pending
6. Validated
7. Queued for processing
8. Processing
9. AI processing completed
10. Awaiting review, where review is required
11. Reviewed or corrected
12. Failed, with a recoverable or terminal reason
13. Deletion pending
14. Deleted or retention-expired

The implementation MAY use different internal state names, but it MUST preserve equivalent observable lifecycle semantics.

## 9.4 Requirements

| ID | Priority | Requirement |
|---|---|---|
| REC-001 | P0 | Each recording MUST have a stable unique identifier. |
| REC-002 | P0 | Each recording MUST be associated with an organization and an authorized uploader or source. |
| REC-003 | P0 | The system MUST capture relevant metadata, including file type, size, duration when available, upload time, and source. |
| REC-004 | P0 | The system MUST validate file type, size, and basic integrity before processing. |
| REC-005 | P0 | The system MUST reject unsupported or unsafe files with an actionable reason. |
| REC-006 | P0 | Upload operations MUST support retry after transient network failures. |
| REC-007 | P0 | The system MUST prevent duplicate processing caused by repeated upload or job requests. |
| REC-008 | P0 | The system MUST maintain separate upload and processing states. |
| REC-009 | P0 | The system MUST preserve failure reason and relevant diagnostic metadata. |
| REC-010 | P0 | Authorized users MUST be able to see recording status and permitted processing results. |
| REC-011 | P0 | Recording access MUST be tenant-scoped and permission-checked. |
| REC-012 | P0 | The system MUST enforce configured retention and deletion policies. |
| REC-013 | P0 | Deletion MUST address the recording object and associated derived data according to the approved deletion policy. |
| REC-014 | P0 | The system MUST record audit events for sensitive recording access, review, export, and deletion actions. |
| REC-015 | P1 | The system SHOULD support resumable/chunked upload where justified by file size and network conditions. |
| REC-016 | P1 | The system SHOULD provide recording health metrics such as upload success, processing completion, and failure rate. |
| REC-017 | P1 | The system SHOULD support configurable processing priorities and retention classes. |

## 9.5 Duplicate detection

The system SHOULD use a combination of stable client-generated upload identifiers and server-side metadata or content fingerprints. Duplicate detection MUST avoid incorrectly merging distinct recordings. The exact fingerprinting method is a TDD decision.

## 9.6 Recording consent and lawful use

The organization is responsible for ensuring that its recording practices comply with applicable law, customer commitments, and internal policies. DialNest MUST provide configuration and user-facing mechanisms needed to communicate recording status or consent requirements where applicable. Legal obligations vary by jurisdiction and use case; the product MUST undergo legal review before pilot deployment.

---

# 10. Core Universal CRM

## 10.1 Overview

The CRM MUST provide a common data and workflow foundation across industries. Industry-specific configuration MUST extend or tailor the shared model without fragmenting core identity, ownership, access, audit, and activity concepts.

## 10.2 Core entities

The P0 model MUST support the following concepts:

- **Lead:** a prospective customer or opportunity source requiring qualification.
- **Contact:** a person associated with a customer, organization, or business relationship.
- **Account/Customer:** an individual or organization represented as a customer or business entity.
- **Opportunity/Deal:** a potential commercial or outcome-oriented engagement tracked through a pipeline.
- **Activity:** a recorded interaction or business event, such as a call, meeting, email, note, or visit.
- **Task:** an assigned action with owner, due date, status, and optional relationship to CRM records.
- **Pipeline:** a configurable sequence of stages used to track a process.
- **User/Owner:** the employee or team responsible for a record or activity.

The exact naming shown in the UI MAY be configurable by industry, while the underlying canonical concepts remain stable.

## 10.3 CRM requirements

| ID | Priority | Requirement |
|---|---|---|
| CRM-001 | P0 | Authorized users MUST be able to create, view, update, and archive leads. |
| CRM-002 | P0 | Authorized users MUST be able to create, view, update, and archive contacts. |
| CRM-003 | P0 | Authorized users MUST be able to create, view, update, and archive accounts/customers. |
| CRM-004 | P0 | Authorized users MUST be able to create, view, update, and archive opportunities/deals. |
| CRM-005 | P0 | CRM records MUST support ownership and permitted team assignment. |
| CRM-006 | P0 | CRM records MUST support relevant relationships to other CRM entities. |
| CRM-007 | P0 | The system MUST maintain a chronological activity history for supported CRM records. |
| CRM-008 | P0 | Users MUST be able to create and manage tasks within their permission scope. |
| CRM-009 | P0 | Tasks MUST support owner, status, due date, and relevant record association. |
| CRM-010 | P0 | The system MUST support configurable pipelines and stages for the pilot use cases. |
| CRM-011 | P0 | The system MUST validate stage transitions according to configured rules. |
| CRM-012 | P0 | The system MUST record ownership and important lifecycle changes in the audit/history model. |
| CRM-013 | P0 | The system MUST provide search and filtering for core CRM records. |
| CRM-014 | P0 | The system MUST prevent duplicate creation where a configured duplicate rule identifies a likely match. |
| CRM-015 | P1 | Authorized users SHOULD be able to merge duplicate records while preserving permitted history and relationships. |
| CRM-016 | P1 | The system SHOULD support configurable custom fields with data types and validation. |
| CRM-017 | P1 | The system SHOULD support saved filters and views. |
| CRM-018 | P1 | The system SHOULD support bulk import and export with validation and permission checks. |
| CRM-019 | P1 | The system SHOULD provide configurable record layouts by industry or role. |
| CRM-020 | P2 | The system MAY support advanced relationship graphs and cross-entity automation. |

## 10.4 Data validation and lifecycle

The system MUST validate required fields and configured constraints at the server boundary. Archiving MUST be preferred over destructive deletion for business records where history or auditability must be retained. Deletion behavior MUST follow documented retention and legal requirements.

## 10.5 Industry configuration

The platform SHOULD support configuration of:
- Display terminology for canonical entities.
- Custom fields and validation rules.
- Pipelines and stage names.
- Required fields by stage.
- Activity types.
- Task types and templates.
- Dashboard metrics.
- Workflow triggers and actions.
- Industry-specific forms and record layouts.

Industry configuration MUST NOT bypass tenant isolation, authorization, validation, or audit requirements.

---

# 11. AI Call Intelligence and Governance

## 11.1 Overview

AI call intelligence converts authorized recordings into useful, reviewable information. The system MAY provide transcription, summaries, structured extraction, conversation classification, evaluation, and recommendations.

AI output is probabilistic and MUST be presented as an assistive result rather than unquestionable fact.

## 11.2 AI capability requirements

| ID | Priority | Requirement |
|---|---|---|
| AI-001 | P0 | The system MUST be able to submit eligible recordings for configured AI processing. |
| AI-002 | P0 | The system MUST associate each AI result with the source recording and organization. |
| AI-003 | P0 | The system MUST preserve processing status and failure reason for each AI task. |
| AI-004 | P0 | The system SHOULD provide transcription for supported languages and audio conditions validated for the pilot. |
| AI-005 | P0 | The system MUST provide a concise call summary when processing succeeds. |
| AI-006 | P0 | The system SHOULD extract configured structured fields, such as customer intent, requirements, objections, commitments, and next steps, when supported by evidence. |
| AI-007 | P0 | The system MUST distinguish extracted facts, model inferences, and recommendations in the user experience or data representation. |
| AI-008 | P0 | AI-generated claims SHOULD link to timestamps, transcript segments, or other source evidence when technically available. |
| AI-009 | P0 | The system MUST communicate uncertainty or missing evidence rather than inventing details. |
| AI-010 | P0 | Authorized users MUST be able to review and correct supported AI outputs. |
| AI-011 | P0 | Corrections MUST be stored separately from the original model output, with reviewer and timestamp. |
| AI-012 | P0 | The system MUST record the AI model/provider configuration and prompt or processing version used for each result. |
| AI-013 | P0 | AI processing MUST respect tenant scope and recording permissions. |
| AI-014 | P0 | AI output MUST NOT autonomously execute consequential actions without an explicitly approved workflow and authorization. |
| AI-015 | P0 | AI output MUST NOT be the sole basis for hiring, firing, discipline, compensation, or other consequential employment decisions. |
| AI-016 | P0 | The system MUST provide a failure state when AI processing is unavailable or unsuccessful. |
| AI-017 | P1 | The system SHOULD support configurable evaluation rubrics and scorecards. |
| AI-018 | P1 | The system SHOULD support organization-specific and industry-specific evaluation criteria. |
| AI-019 | P1 | The system SHOULD support feedback capture to evaluate and improve output quality. |
| AI-020 | P1 | The system SHOULD support controlled prompt/model version experiments with measurable evaluation. |

## 11.3 Evidence and uncertainty

The user interface SHOULD make it possible to determine:
- Which recording and transcript produced the output.
- Which source segment supports a statement.
- Whether a statement is a direct extraction, inference, or recommendation.
- Whether a value is missing, uncertain, or contradicted.
- Whether a human reviewer changed the output.

AI MUST NOT fabricate customer commitments, dates, amounts, names, or next steps when the recording does not support them.

## 11.4 Human review

The system MUST provide a correction and review mechanism for outputs selected for human verification. Review status MUST be distinguishable from processing completion. A human correction MUST NOT silently overwrite the original AI output.

## 11.5 AI quality evaluation

Before pilot release, DialNest MUST define an evaluation dataset representative of pilot languages, accents, recording devices, noise conditions, and conversation types.

Evaluation SHOULD measure:
- Transcription quality.
- Entity and field extraction accuracy.
- Summary factuality.
- Unsupported-claim rate.
- Evidence-link correctness.
- Task and next-step extraction accuracy.
- Latency.
- Cost per processed minute or recording.
- Failure and retry rates.
- Human correction frequency.

Release thresholds MUST be documented before production pilot use. Thresholds are intentionally not fabricated in this SRS; they must be established using representative pilot data and product risk tolerance.

## 11.6 AI cost and usage controls

| ID | Priority | Requirement |
|---|---|---|
| AIC-001 | P0 | The system MUST record AI usage metrics sufficient to estimate cost by tenant and processing type. |
| AIC-002 | P0 | The system MUST support configurable limits or safeguards against uncontrolled repeated processing. |
| AIC-003 | P0 | Retries MUST be bounded and MUST not create duplicate billable processing without an explicit policy. |
| AIC-004 | P0 | The system MUST expose AI processing failures and usage anomalies to authorized operators. |
| AIC-005 | P1 | The system SHOULD support tenant-level usage budgets and alerts. |
| AIC-006 | P1 | The system SHOULD support configurable model and processing settings subject to validation and audit. |

---

# 12. Analytics, Coaching, and Reporting

## 12.1 Overview

DialNest SHOULD provide role-appropriate visibility into CRM activity, pipeline health, employee workload, call processing, and AI-derived operational indicators.

## 12.2 Requirements

| ID | Priority | Requirement |
|---|---|---|
| ANA-001 | P0 | The web application MUST provide a basic organization dashboard. |
| ANA-002 | P0 | Managers MUST be able to view permitted team-level CRM and task summaries. |
| ANA-003 | P0 | Users MUST only see metrics derived from records within their authorized scope. |
| ANA-004 | P0 | The system MUST distinguish missing data from zero values. |
| ANA-005 | P0 | Reports MUST identify relevant date ranges and filters. |
| ANA-006 | P0 | AI-derived metrics MUST disclose their source and limitations. |
| ANA-007 | P1 | The system SHOULD provide configurable call and conversation evaluation scorecards. |
| ANA-008 | P1 | The system SHOULD support team comparisons where access policy permits. |
| ANA-009 | P1 | The system SHOULD support export of authorized reports. |
| ANA-010 | P2 | The system MAY support advanced forecasting and predictive analytics after validation. |

## 12.3 Responsible use

AI-derived scores MUST NOT be represented as objective truth. Managers SHOULD be shown the evidence, sample size, context, and limitations behind an AI-generated score. The system MUST NOT encourage employment decisions based solely on automated scores.

---

# 13. Workflows, Background Processing, and Notifications

## 13.1 Background work

Long-running operations such as audio processing, AI inference, bulk imports, exports, and notification delivery SHOULD execute asynchronously.

## 13.2 Requirements

| ID | Priority | Requirement |
|---|---|---|
| JOB-001 | P0 | Long-running processing MUST not depend on a single client request remaining open. |
| JOB-002 | P0 | Background jobs MUST have stable identifiers and observable states. |
| JOB-003 | P0 | Jobs MUST carry validated tenant and actor context where applicable. |
| JOB-004 | P0 | Job execution MUST be idempotent for operations where duplicate execution could corrupt data or create duplicate side effects. |
| JOB-005 | P0 | Transient failures MUST use bounded retry policies. |
| JOB-006 | P0 | Permanent failures MUST become visible terminal states with diagnostic context. |
| JOB-007 | P0 | The system MUST prevent uncontrolled retry loops. |
| JOB-008 | P0 | Jobs MUST be recoverable after worker or process restart. |
| JOB-009 | P0 | External side effects SHOULD use an outbox or equivalent reliable delivery pattern where loss or duplication is material. |
| JOB-010 | P0 | The system MUST record relevant job lifecycle events. |
| JOB-011 | P1 | The system SHOULD support dead-letter handling or an equivalent failed-job review mechanism. |
| JOB-012 | P1 | The system SHOULD support configurable job priority and concurrency controls. |

## 13.3 Notifications

Notifications MAY be delivered through in-app, push, email, or other approved channels. The delivery provider and channel mix remain architecture decisions.

Requirements:
- Notifications MUST be sent only to authorized recipients.
- Notification content MUST avoid exposing sensitive data unnecessarily.
- Delivery failures MUST be observable.
- Repeated job execution MUST NOT cause uncontrolled duplicate notifications.
- User preferences and organization policy SHOULD be respected.
- Critical security notifications MUST follow a defined delivery policy.

## 13.4 Workflow automation

P0 may include only essential workflow triggers. More advanced configurable workflow builders are P1 unless required by a validated pilot use case. Workflow actions MUST be permission-checked, auditable, and safe to retry.

---

# 14. Data Management and Integrity

## 14.1 Data principles

The system MUST preserve tenant ownership, referential integrity, audit history, and traceability between source recordings and derived AI data.

## 14.2 Requirements

| ID | Priority | Requirement |
|---|---|---|
| DAT-001 | P0 | Primary records MUST use stable identifiers. |
| DAT-002 | P0 | Tenant-owned records MUST be associated with a tenant identifier. |
| DAT-003 | P0 | Relationships MUST enforce valid references and tenant consistency. |
| DAT-004 | P0 | The system MUST validate data at trusted server boundaries. |
| DAT-005 | P0 | Important lifecycle changes MUST preserve actor and timestamp information. |
| DAT-006 | P0 | The system MUST define a consistent time-zone and timestamp storage policy. |
| DAT-007 | P0 | The system MUST define archival, retention, and deletion behavior for each sensitive data class. |
| DAT-008 | P0 | The system MUST prevent unauthorized bulk extraction. |
| DAT-009 | P0 | Data imports MUST provide validation results and row-level error information where feasible. |
| DAT-010 | P0 | Data exports MUST be permission-checked and auditable. |
| DAT-011 | P1 | The system SHOULD support configurable data retention by organization or data category, subject to legal review. |
| DAT-012 | P1 | The system SHOULD support controlled data migration and import reconciliation. |

## 14.3 Data categories

The detailed data classification and retention schedule MUST be finalized before production use. At minimum, the design MUST consider:
- Account and membership data.
- CRM customer and prospect data.
- Call recordings.
- Transcripts.
- AI summaries and extracted fields.
- Human corrections and review metadata.
- Authentication and security events.
- Audit records.
- Operational logs and diagnostic data.
- Integration credentials and secrets.

---

# 15. API and Integration Requirements

## 15.1 API principles

The backend API design MUST be consistent, versionable, authenticated, authorized, tenant-scoped, and documented. The exact API style and backend framework remain open architecture decisions.

## 15.2 Requirements

| ID | Priority | Requirement |
|---|---|---|
| API-001 | P0 | Protected APIs MUST require valid authentication. |
| API-002 | P0 | APIs MUST enforce authorization on the server. |
| API-003 | P0 | APIs MUST validate tenant context and resource ownership. |
| API-004 | P0 | APIs MUST validate request payloads and return structured validation errors. |
| API-005 | P0 | APIs MUST avoid exposing internal stack traces or secrets to clients. |
| API-006 | P0 | APIs MUST use consistent error semantics and correlation identifiers. |
| API-007 | P0 | APIs supporting list operations MUST define pagination and filtering behavior. |
| API-008 | P0 | APIs that may be retried by clients MUST define idempotency behavior where appropriate. |
| API-009 | P0 | Upload APIs MUST validate file metadata and authorization before accepting content. |
| API-010 | P0 | Integration credentials MUST be stored and accessed securely. |
| API-011 | P1 | APIs SHOULD support explicit versioning and deprecation policy. |
| API-012 | P1 | The system SHOULD provide integration health and failure visibility. |

## 15.3 Integration boundaries

Potential integration categories include:
- AI inference and transcription.
- Object/file storage.
- Authentication or identity services.
- Email and push notification services.
- Telephony or recording sources.
- Analytics and monitoring.
- Customer data import/export.
- External CRM or business systems.

No specific vendor is mandated by this SRS unless separately approved in the decision register.

---

# 16. Security and Privacy

## 16.1 Security objectives

DialNest MUST protect confidentiality, integrity, and availability of tenant and platform data. Security controls MUST apply to web, Android, APIs, storage, background jobs, integrations, and operational tooling.

## 16.2 Requirements

| ID | Priority | Requirement |
|---|---|---|
| SEC-001 | P0 | All production traffic MUST use encrypted transport. |
| SEC-002 | P0 | Passwords, tokens, and secrets MUST NOT be stored in plaintext. |
| SEC-003 | P0 | Authentication credentials and refresh mechanisms MUST follow a documented secure lifecycle. |
| SEC-004 | P0 | Authorization MUST be enforced server-side for every protected operation. |
| SEC-005 | P0 | Secrets MUST NOT be committed to source control or exposed in client bundles. |
| SEC-006 | P0 | Sensitive data MUST be protected at rest using controls appropriate to the selected infrastructure. |
| SEC-007 | P0 | File access MUST use authorization checks and appropriately scoped access mechanisms. |
| SEC-008 | P0 | The system MUST validate and constrain uploaded files. |
| SEC-009 | P0 | The system MUST protect against common web and API security risks. |
| SEC-010 | P0 | Administrative and security-sensitive actions MUST be audited. |
| SEC-011 | P0 | The system MUST provide a process for credential rotation and revocation. |
| SEC-012 | P0 | The system MUST support account and membership deactivation. |
| SEC-013 | P0 | The system MUST define incident response and security escalation procedures before production use. |
| SEC-014 | P0 | The system MUST define backup and recovery controls for critical data. |
| SEC-015 | P0 | The system MUST provide data deletion and retention mechanisms consistent with approved policy. |
| SEC-016 | P1 | The system SHOULD support stronger authentication controls for privileged users. |
| SEC-017 | P1 | The system SHOULD support periodic access reviews for privileged and support roles. |

## 16.3 Privacy requirements

- Data collection MUST be limited to legitimate product and operational purposes.
- Recording and transcript access MUST be restricted to authorized users.
- The organization MUST be able to understand applicable recording and consent obligations.
- Retention periods MUST be defined and enforced.
- Deletion workflows MUST consider recordings, transcripts, derived AI outputs, indexes, caches, and backups according to the approved policy.
- Sensitive content SHOULD be minimized in logs, notifications, and analytics.
- Data processing by external providers MUST be reviewed for contractual, privacy, and security implications.
- The product MUST provide clear disclosures about AI-generated content and its limitations.

## 16.4 Audit requirements

Audit records SHOULD include:
- Actor and organization.
- Action and target resource.
- Timestamp.
- Result or outcome.
- Relevant request/correlation identifier.
- Context necessary for security investigation.

Audit records MUST be protected against unauthorized modification and access. The exact immutability and retention implementation is a TDD/operations decision.

---

# 17. Non-Functional Requirements

## 17.1 Performance

| ID | Priority | Requirement |
|---|---|---|
| NFR-PERF-001 | P0 | Common interactive CRM actions SHOULD complete within an agreed response-time budget under the pilot's expected load. |
| NFR-PERF-002 | P0 | Long-running AI and media operations MUST be asynchronous and expose status. |
| NFR-PERF-003 | P0 | List and search endpoints MUST use bounded result sizes and pagination. |
| NFR-PERF-004 | P1 | Performance budgets MUST be measured using representative pilot data and traffic. |

Numerical latency targets MUST be agreed during technical design and pilot planning rather than invented without workload evidence.

## 17.2 Availability and reliability

| ID | Priority | Requirement |
|---|---|---|
| NFR-REL-001 | P0 | The system MUST fail gracefully when an external provider is unavailable. |
| NFR-REL-002 | P0 | Failed uploads and jobs MUST have a defined retry or recovery path. |
| NFR-REL-003 | P0 | A worker restart MUST NOT corrupt recording or CRM lifecycle state. |
| NFR-REL-004 | P0 | Critical data MUST be backed up according to an approved schedule and recovery objective. |
| NFR-REL-005 | P1 | Availability, recovery time, and recovery point objectives SHOULD be defined before production scale-up. |

## 17.3 Scalability

The architecture SHOULD support horizontal growth of stateless application workloads and independent scaling of media/AI processing where justified. Initial deployment MAY use a modular monolith with clearly separated modules and asynchronous workers. This is a recommendation for TDD evaluation, not a binding architecture decision.

## 17.4 Maintainability

- Modules MUST have clear responsibilities and interfaces.
- Business rules MUST not be duplicated across clients.
- Configuration MUST be separated from source code.
- Database changes MUST be versioned and deployable.
- Critical workflows MUST have automated tests.
- API and domain behavior MUST be documented.

## 17.5 Usability and accessibility

- Core employee workflows SHOULD minimize unnecessary steps.
- Error messages MUST explain what failed and what the user can do next.
- Status labels MUST be understandable and consistent.
- Important actions MUST not rely only on color.
- Web experiences SHOULD support keyboard navigation and accessible semantics.
- Mobile experiences SHOULD account for small screens and intermittent connectivity.

## 17.6 Compatibility

Supported Android versions, device classes, browsers, and minimum hardware requirements MUST be documented before pilot release. Compatibility MUST be tested against the actual pilot device matrix.

---

# 18. Error Handling and Recovery

## 18.1 General behavior

The system MUST distinguish validation errors, authorization failures, missing resources, rate limits, transient infrastructure failures, provider failures, and permanent processing failures.

## 18.2 Requirements

| ID | Priority | Requirement |
|---|---|---|
| ERR-001 | P0 | User-facing errors MUST be actionable and MUST NOT reveal secrets or internal stack traces. |
| ERR-002 | P0 | Each failed asynchronous operation MUST expose a meaningful state and safe retry behavior. |
| ERR-003 | P0 | The system MUST use bounded retry policies with backoff for transient failures. |
| ERR-004 | P0 | Non-retryable failures MUST not be retried indefinitely. |
| ERR-005 | P0 | Repeated requests MUST not create duplicate business side effects. |
| ERR-006 | P0 | The system MUST preserve enough diagnostic context for authorized troubleshooting. |
| ERR-007 | P0 | The system MUST correlate client-visible errors with server-side logs where feasible. |
| ERR-008 | P1 | Authorized operators SHOULD be able to reprocess eligible failed jobs safely. |

## 18.3 Recovery

Recovery procedures MUST define how to handle:
- Interrupted uploads.
- Stuck processing jobs.
- AI provider outages.
- Notification delivery failures.
- Worker restarts.
- Partial imports.
- Failed data migrations.
- Storage access failures.
- Accidental deletion or corruption.

Recovery operations MUST preserve tenant context and auditability.

---

# 19. Observability, Audit, and Operations

## 19.1 Observability requirements

| ID | Priority | Requirement |
|---|---|---|
| OPS-001 | P0 | The system MUST produce structured application logs. |
| OPS-002 | P0 | Logs MUST include correlation identifiers for relevant requests and jobs. |
| OPS-003 | P0 | Logs MUST avoid unnecessary sensitive customer content and secrets. |
| OPS-004 | P0 | The system MUST monitor application errors and critical background job failures. |
| OPS-005 | P0 | The system MUST expose recording upload and processing health. |
| OPS-006 | P0 | The system MUST track AI usage and processing failures. |
| OPS-007 | P0 | The system MUST provide an operational method to identify stuck or repeatedly failing jobs. |
| OPS-008 | P0 | Security-relevant events MUST be auditable. |
| OPS-009 | P1 | The system SHOULD provide tenant-aware operational dashboards without exposing cross-tenant customer data. |
| OPS-010 | P1 | The system SHOULD support alert thresholds for critical failure rates and usage anomalies. |

## 19.2 Operational readiness

Before pilot launch, the team MUST document:
- Deployment and rollback procedure.
- Environment and secret management.
- Database migration procedure.
- Backup and restore procedure.
- Incident response contacts and escalation.
- Provider outage handling.
- Data deletion and retention operations.
- Tenant suspension and reactivation.
- Support access controls.
- AI usage and cost monitoring.
- Recording processing recovery.

---

# 20. Architecture and Technology Decision Boundaries

## 20.1 Confirmed decision

| Area | Decision | Status |
|---|---|---|
| Web frontend | Next.js + TypeScript | **Confirmed** |

## 20.2 Open technology decisions

The following choices MUST be resolved in the TDD or an explicit architecture decision record:

| Area | Decision required | Status |
|---|---|---|
| Android application | Native Kotlin, cross-platform framework, or other approach | Open |
| Backend | Framework and runtime | Open |
| Database | Relational/document database and tenancy strategy | Open |
| Authentication | Identity provider and session/token design | Open |
| File storage | Object storage and access model | Open |
| AI provider/model | Provider, transcription, inference, and evaluation strategy | Open |
| Background processing | Queue, worker, scheduler, and retry design | Open |
| Hosting | Cloud provider, environments, and deployment topology | Open |
| Notifications | Push/email/in-app providers | Open |
| Real-time updates | Polling, SSE, WebSocket, or another approach | Open |
| Search | Database search or dedicated search service | Open |
| Monitoring | Logs, metrics, tracing, and alerting stack | Open |
| Billing | Subscription and usage metering approach | Open / later scope |

## 20.3 Architecture guidance

A modular monolith with well-defined domain boundaries and separate asynchronous workers SHOULD be evaluated for the initial release. It can reduce operational complexity while allowing later extraction of independently scalable components. This is guidance, not a final architecture mandate.

Potential logical modules:
- Identity and access
- Organization and membership
- CRM
- Tasks and activities
- Recording ingestion and storage
- AI orchestration and review
- Analytics and reporting
- Notifications and workflow
- Audit and operations
- Platform administration

## 20.4 Architecture constraints

- Tenant context MUST propagate through every layer.
- Business authorization MUST be enforced outside the client.
- AI and media processing MUST be asynchronous.
- External provider failures MUST not corrupt core CRM data.
- Sensitive credentials MUST remain server-side.
- Domain modules MUST have explicit ownership of their data and behavior.

---

# 21. Testing and Verification

## 21.1 Test strategy

The project MUST use a layered test strategy:
- Unit tests for domain logic and validation.
- Integration tests for persistence, APIs, storage, and job processing.
- Authorization and tenant isolation tests.
- End-to-end tests for critical web and Android workflows.
- AI evaluation tests using representative datasets.
- Security testing.
- Performance and reliability testing appropriate to pilot scale.
- Regression testing for release candidates.

## 21.2 Minimum test requirements

| ID | Priority | Requirement |
|---|---|---|
| TST-001 | P0 | Every P0 functional requirement MUST have a verification method. |
| TST-002 | P0 | Critical business rules MUST have automated unit or integration tests. |
| TST-003 | P0 | Tenant isolation MUST be tested across APIs, storage, jobs, search, and analytics. |
| TST-004 | P0 | Role and permission boundaries MUST be tested for each major resource category. |
| TST-005 | P0 | Recording upload retry and duplicate handling MUST be tested. |
| TST-006 | P0 | Background job retry, idempotency, and recovery MUST be tested. |
| TST-007 | P0 | AI output MUST be evaluated for factuality and unsupported claims. |
| TST-008 | P0 | AI review and correction MUST preserve original output and reviewer history. |
| TST-009 | P0 | Data retention and deletion workflows MUST be tested. |
| TST-010 | P0 | Critical security controls MUST be tested before pilot deployment. |
| TST-011 | P1 | Supported device and browser combinations SHOULD be covered by a documented compatibility matrix. |
| TST-012 | P1 | Load and performance tests SHOULD represent expected pilot usage. |

## 21.3 Acceptance criteria

A feature is not complete solely because its happy path works. Acceptance MUST include:
- Authorization and negative-path behavior.
- Validation and error states.
- Tenant isolation.
- Audit behavior where applicable.
- Retry and duplicate behavior for asynchronous operations.
- Relevant accessibility and usability checks.
- Observability sufficient to troubleshoot production failures.

---

# 22. Pilot Readiness and Release Gates

The initial pilot MUST NOT be considered ready until all P0 gates below are satisfied.

## 22.1 Product gates

- [ ] Pilot industry/use cases are explicitly defined.
- [ ] Pilot organizations and user roles are identified.
- [ ] Core CRM workflows are validated with representative users.
- [ ] Android device and OS compatibility is documented.
- [ ] Recording intake limitations are clearly communicated.
- [ ] AI outputs are reviewed against representative pilot data.
- [ ] Human correction workflow is usable.
- [ ] Known limitations are documented for pilot users.

## 22.2 Security and privacy gates

- [ ] Tenant isolation tests pass.
- [ ] Role and permission tests pass.
- [ ] Secrets are not exposed in source control or client bundles.
- [ ] Transport and storage protections are configured.
- [ ] Recording access is permission-checked.
- [ ] Retention and deletion policies are approved.
- [ ] Recording consent and privacy responsibilities are reviewed.
- [ ] Support access is restricted and audited.
- [ ] Incident response and escalation are documented.

## 22.3 Reliability and operations gates

- [ ] Upload retry and recovery are tested.
- [ ] Job idempotency and bounded retries are tested.
- [ ] Provider outage behavior is tested.
- [ ] Failed jobs are visible and recoverable where appropriate.
- [ ] Backups and restore procedure are tested.
- [ ] Logs, metrics, and alerts cover critical workflows.
- [ ] Deployment and rollback procedures are documented.
- [ ] AI usage and cost controls are active.

## 22.4 Quality gates

- [ ] P0 requirements have acceptance tests.
- [ ] Critical defects are resolved or formally accepted.
- [ ] AI quality thresholds are defined and met on representative data.
- [ ] Performance targets are defined and validated at pilot scale.
- [ ] Android and web regression tests pass.
- [ ] Data migration and import behavior are verified.

---

# 23. Risks and Controls

| Risk | Impact | Control |
|---|---|---|
| Android call recording restrictions | Inconsistent or unavailable automatic recording | Make manual import the P0 baseline; validate device-specific integrations; disclose limitations |
| Cross-tenant data exposure | Severe privacy and security incident | Centralized tenant scoping, negative tests, storage/job/search isolation |
| AI hallucination or incorrect extraction | Incorrect CRM actions or decisions | Evidence links, uncertainty, human review, correction history, quality evaluation |
| AI cost escalation | Unpredictable operating cost | Usage metering, limits, bounded retries, duplicate prevention, alerts |
| Provider outage | Delayed transcription or processing | Asynchronous jobs, retry policy, visible failure states, provider abstraction where appropriate |
| Over-generalized CRM model | Poor fit for pilot industries | Validate representative workflows; shared core plus configurable industry layer |
| Premature microservices | Operational complexity and slower delivery | Evaluate modular monolith first; extract services only with evidence |
| Recording privacy non-compliance | Legal and reputational risk | Legal review, consent responsibilities, retention/deletion controls, access audit |
| Weak AI evaluation | Poor customer trust and unreliable recommendations | Representative evaluation set, measurable thresholds, human feedback |
| Unclear organization hierarchy | Incorrect access and reporting | Explicit hierarchy model, scoped permissions, test cases |
| Background job duplication | Duplicate AI charges or notifications | Idempotency keys, outbox/equivalent patterns, bounded retries |
| Inadequate observability | Slow incident diagnosis | Structured logs, correlation IDs, metrics, alerts, operational dashboards |

---

# 24. Open Decisions Register

The following decisions remain open and MUST be resolved before the relevant implementation or production commitment.

| ID | Decision | Why it matters | Required output |
|---|---|---|---|
| DEC-001 | Android implementation technology | Device compatibility, recording access, maintenance | Architecture decision record and device spike |
| DEC-002 | Backend framework/runtime | API, security, team capability, operational model | TDD decision |
| DEC-003 | Database and tenant isolation strategy | Data integrity, isolation, query patterns | Data model and threat analysis |
| DEC-004 | Authentication provider and session design | Security and account lifecycle | Authentication design |
| DEC-005 | File/object storage | Recording upload, retention, access | Storage design and cost model |
| DEC-006 | AI provider and models | Quality, language coverage, cost, privacy | Evaluation report and provider decision |
| DEC-007 | Queue and worker technology | Reliability and asynchronous processing | Job architecture |
| DEC-008 | Hosting and deployment topology | Availability, cost, compliance | Deployment architecture |
| DEC-009 | Notification providers | Delivery reliability and channel support | Notification design |
| DEC-010 | Real-time update mechanism | Processing status and collaboration UX | Interaction design decision |
| DEC-011 | Search strategy | CRM search scale and relevance | Search design |
| DEC-012 | Observability stack | Production diagnosis and alerting | Operations design |
| DEC-013 | Data retention schedule | Legal, privacy, storage cost | Approved retention matrix |
| DEC-014 | Recording consent and disclosure model | Lawful recording and customer trust | Legal/product policy |
| DEC-015 | Pilot industries and workflows | Validates universal CRM assumptions | Pilot scope document |
| DEC-016 | AI quality thresholds | Release confidence and acceptable error | Evaluation specification |
| DEC-017 | Performance and availability targets | Measurable non-functional acceptance | SLO/SLA proposal |
| DEC-018 | Billing and usage metering | Commercial model and cost recovery | Commercial/technical decision |
| DEC-019 | Custom fields and industry configuration depth | Flexibility versus complexity | Configuration model |
| DEC-020 | Data migration and import scope | Pilot onboarding and adoption | Migration specification |

---

# 25. Change Control and Traceability

## 25.1 Change control

Changes to this SRS MUST be reviewed for impact on:
- Product scope and release priority.
- User roles and authorization.
- Tenant isolation.
- Data model and migration.
- API contracts.
- Mobile and web behavior.
- AI quality and cost.
- Security and privacy.
- Testing and acceptance criteria.
- Operational readiness.

Material changes MUST be recorded in the revision history and linked to the relevant requirement identifiers.

## 25.2 Traceability

Each requirement identifier MUST be traceable to:
1. A product objective or source requirement.
2. A design element or technical decision.
3. An implementation task or module.
4. One or more verification tests.
5. Release status.

The implementation team SHOULD maintain a requirements traceability matrix (RTM) in the project repository or delivery system.

## 25.3 Requirement status

Suggested implementation statuses:
- Proposed
- Approved
- Designed
- In Development
- Implemented
- Verified
- Deferred
- Rejected

A requirement MUST NOT be marked Verified solely because code has been merged. Verification evidence is required.

---

# 26. Source Synthesis and Consolidation Notes

This version consolidates the DialNest product baseline with useful engineering practices identified during review of the related SRS documents.

| Source | Contributions incorporated into this baseline |
|---|---|
| DialNest SRS | Authoritative product direction, universal CRM foundation, tenant model, product scope, and DialNest-specific requirements |
| CallSync Technical SRS | Android employee workflows, recording lifecycle, authentication and organization management, security requirements, and acceptance-test discipline |
| SalesLoop SRS | AI evaluation, quality measurement, cost governance, failure recovery, idempotency, and engineering guardrails |
| DialNest Technical SRS | Modular architecture considerations, tenant context propagation, durable background processing, recording lifecycle, recovery, and real-time update considerations |

## 26.1 Consolidation rules

- DialNest remains the authoritative product baseline.
- Useful requirements from related documents are adapted to DialNest rather than copied without context.
- Conflicting technology choices are not silently adopted.
- Next.js with TypeScript remains the only confirmed frontend technology decision.
- Backend, Android framework, database, authentication, storage, AI provider/model, queue, hosting, notification, and real-time choices remain open until explicitly approved.
- Android automatic call recording is not treated as universally available.
- AI output is treated as assistive and reviewable.
- Tenant isolation applies across the complete system, not only the API or UI.
- A modular monolith is an architecture recommendation for evaluation, not a fixed requirement.

## 26.2 Baseline recommendation

Treat this SRS as the consolidated requirements baseline for the next design phase. The next engineering artifact SHOULD be a Technical Design Document (TDD) that resolves the open decisions register, defines the canonical data model, documents tenant isolation enforcement, specifies the recording and AI processing pipeline, and maps the P0 requirements to concrete components and tests.

Do not allow implementation choices from related SRS documents to become DialNest decisions without explicit product and architecture approval.

---

# Appendix A — Minimum P0 Domain Coverage

| Domain | P0 outcome |
|---|---|
| Identity | Secure authentication and membership lifecycle |
| Organization | Tenant setup, roles, teams, and hierarchy |
| Authorization | Server-side role and scope enforcement |
| CRM | Leads, contacts, accounts/customers, opportunities, activities, tasks |
| Android | Employee workflows and authorized recording import |
| Recording | Upload, validation, lifecycle, retry, duplicate protection |
| AI | Transcription/summary/extraction for validated pilot cases, review, correction |
| Analytics | Basic dashboards and scoped summaries |
| Background jobs | Durable status, bounded retries, idempotency, recovery |
| Security | Tenant isolation, protected secrets, audit, retention/deletion |
| Operations | Logs, metrics, failure visibility, backup and recovery |
| Testing | Functional, authorization, tenant isolation, AI quality, reliability |

# Appendix B — Minimum End-to-End Acceptance Scenarios

1. An organization owner creates an organization and invites an administrator.
2. The administrator creates teams and onboards employees with scoped roles.
3. An employee signs in to Android and sees only assigned CRM records and tasks.
4. The employee creates or updates a permitted CRM activity.
5. The employee imports an authorized audio recording.
6. The upload survives a transient network interruption without creating uncontrolled duplicates.
7. The server validates the file and records the upload and processing states.
8. A background worker processes the recording and records success or a meaningful failure.
9. AI output is linked to the source recording and exposes uncertainty or missing evidence.
10. An authorized reviewer corrects an AI field without overwriting the original model output.
11. A manager views permitted team-level CRM and call intelligence summaries.
12. A user from another tenant attempts to access the recording and is denied.
13. A revoked employee attempts to access the organization and is denied.
14. A failed AI job is visible and can be retried according to policy without uncontrolled duplicate processing.
15. An authorized deletion request applies the approved retention/deletion policy to the recording and associated derived data.
16. Operational staff can trace a failed request or job using correlation identifiers without exposing sensitive customer content.

---

**End of preserved DialNest SRS v1.1 — Consolidated Final Baseline**


---

# PART III — V2.0 IMPLEMENTATION ADDENDA

## A. Conflict resolution and source-of-truth order

When Antigravity encounters conflicting statements, apply this order and document the conflict:

1. Explicit product-owner instruction in the current project conversation.
2. Confirmed decisions recorded in a dated ADR or approved decision register.
3. The preserved DialNest SRS v1.1 product requirements and priorities.
4. This v2.0 implementation contract for repository, environment, architecture hygiene, and phase execution.
5. Recommended technical defaults in this document.
6. Agent inference.

Agent inference MUST never override an explicit requirement or become an owner-approved decision by implication. If a conflict affects security, privacy, tenant isolation, data loss, cost, provider choice, or external actions, stop the affected work and request a decision.

## B. Minimum architecture decision record template

Every ADR MUST use this structure:

```markdown
# ADR-XXX: <Decision title>

- Status: Proposed | Accepted | Rejected | Superseded
- Date:
- Owner approval:
- Requirement IDs:

## Context
## Decision drivers
## Options considered
## Decision
## Consequences and trade-offs
## Security / privacy impact
## Cost and free-tier constraints
## Migration and rollback
## Verification plan
```

## C. Minimum API contract checklist

For every endpoint, document:

- Method and path.
- Purpose and owning domain.
- Authentication requirement.
- Permission and scope requirement.
- Tenant-context resolution.
- Path/query/body schema and validation.
- Success response schema.
- Error codes/statuses.
- Pagination/filter/sort behavior.
- Idempotency/concurrency behavior.
- Audit/telemetry behavior.
- Rate limit and abuse controls.
- Integration and automated test references.

## D. Minimum data dictionary checklist

For every table/entity, document:

- Business meaning and owning module.
- Primary key and tenant ownership.
- Foreign keys and delete behavior.
- Required/optional fields and constraints.
- Sensitive-data classification.
- Read/write roles and scope.
- Indexes and expected query patterns.
- Audit/history behavior.
- Retention/deletion behavior.
- Migration history and seed policy.

## E. UI quality checklist

For every major page, verify:

- Role-aware navigation and actions.
- Active organization clearly visible.
- Responsive layout.
- Loading, empty, error, permission-denied, and success states.
- Keyboard navigation and visible focus.
- Form validation and safe destructive-action confirmation.
- Pagination and large-data behavior.
- No fake metrics or placeholder controls.
- No tenant data leakage after switching organizations.
- Visual consistency with DialNest design tokens and the audited reference.

## F. Explicit unresolved items before a production pilot

The agent MUST maintain an owner-facing list of unresolved decisions, at minimum:

1. Complete the supervised CallOS crawl at https://callos.in/ and record the crawl artifacts and access limitations in docs/competitor-research/callos/.
2. Backend framework/runtime and deployment topology.
3. Android framework and supported OS/device matrix.
4. Database provider, RLS/tenant enforcement, and backup plan.
5. Identity provider, token/session flow, and account recovery.
6. Private audio storage provider, upload limits, and deletion behavior.
7. AI provider/model, supported languages/dialects, and quality thresholds.
8. Queue/worker provider and durable retry behavior.
9. Real-time transport and event replay policy.
10. Email and push providers (separate decisions).
11. Hosting free-tier ceilings and production readiness.
12. Recording notice/consent responsibilities and lawful basis.
13. Recording/transcript/derived-data retention schedule.
14. Pilot industries, organization size, user count, and representative workflows.
15. Availability, performance, recovery, and support targets.
16. Data migration/import scope.
17. Whether billing/usage metering is needed in the pilot.

These items do not all block local scaffolding. They block the specific capability or release commitment that depends on them.

## G. Version 2.1 revision history

| Version | Date | Description |
|---|---|---|
| 1.1 | 8 Dec 2026 | Consolidated product requirements baseline. |
| 2.0 | 8 Dec 2026 | Added Antigravity implementation contract, confirmed Next.js/TypeScript/Tailwind frontend, standard repository layout, strict environment-driven configuration, initial dashboard-reference procedure, modular architecture, API/data/security/AI/recording implementation rules, phased build gates, testing, CI/CD, traceability, and final acceptance checklist. Preserved the v1.1 requirements baseline in full. |
| 2.1 | 8 Dec 2026 | Replaced the generic dashboard crawl placeholder with a supervised competitor-research brief for CallOS at https://callos.in/, including crawl coverage, authentication/legal boundaries, evidence requirements, deliverable paths, competitive gap analysis, and rules for translating observations into proposed DialNest requirements. |

**End of DialNest SRS v2.1 — One-Shot Antigravity Implementation Specification**
