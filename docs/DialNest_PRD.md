# DialNest — Product Requirements Document

Version 1.2 (final consolidated product baseline)

Sales-first business operating platform with configurable CRM and AI-powered conversation intelligence

India-first product definition • 8 December 2026

Status: Consolidated product baseline aligned with approved DialNest direction and technical architecture decisions; pilot decisions remain open

| Document field  | Definition                                                                                                                     |
|-----------------|--------------------------------------------------------------------------------------------------------------------------------|
| Purpose         | Define what DialNest must enable and why, with observable acceptance criteria.                                                 |
| Audience        | Product, design, engineering, data/AI, operations, security, and business stakeholders.                                        |
| Scope principle | This PRD is technology-agnostic. Architecture, schemas, APIs, vendors, and detailed implementation belong in the separate TDD. |
| Decision status | User-confirmed decisions are distinguished from recommendations, assumptions, and unresolved items throughout.                 |

## Document guide

This document is a complete product baseline. Priorities describe release intent, while requirements and stories describe observable outcomes. “P0” is the minimum usable launch baseline; P1 and P2 are staged enhancements.

| Section | Contents                                                                       |
|---------|--------------------------------------------------------------------------------|
| 01      | Executive summary and product vision                                           |
| 02      | Problem, goals, and non-goals                                                  |
| 03      | Market, personas, and organization model                                       |
| 04      | Product scope and module definitions                                           |
| 05      | Priorities and release boundaries                                              |
| 06      | Functional requirements                                                        |
| 07      | Role-based user stories and acceptance criteria                                |
| 08      | Key user journeys and business rules                                           |
| 09      | UX, platform, AI, and call lifecycle requirements                              |
| 10      | Analytics, workflows, integrations, and notifications                          |
| 11      | Security, privacy, and data governance                                         |
| 12      | Non-functional requirements                                                    |
| 13      | Success measures                                                               |
| 14      | Roadmap, risks, dependencies, assumptions, and open decisions                  |
| 15      | Requirements-to-story traceability                                             |
| 16–19   | Universal CRM model, source decisions, operating safeguards, and pilot quality |
| 20      | Approved implementation direction and SRS handoff                              |
| 21      | Product-owner decision register                                                |
| 22      | Change log                                                                     |

### Decision labels

| Label          | Meaning                                                                                                     |
|----------------|-------------------------------------------------------------------------------------------------------------|
| Confirmed      | Explicitly selected or stated by the product owner in the referenced project conversation or current brief. |
| Recommendation | A product choice proposed here to make the requirements actionable; review during product planning.         |
| Assumption     | A planning premise used where no explicit decision exists.                                                  |
| Open           | A decision that remains intentionally unresolved; it must not be treated as a launch commitment.            |

## 01. Executive summary and product vision

### Consolidated direction and release interpretation

DialNest has a **sales-first go-to-market strategy in India**, while its underlying CRM and organization model remain **industry-independent and configurable**. This is not a commitment to deliver every industry workflow at launch. The first release validates a repeatable lead/customer → conversation → insight → follow-up workflow with one selected pilot cohort. The longer-term ambition is a **Complete Business Operating Platform**, but each adjacent business capability must be separately discovered, prioritized, and approved.

The MVP must not be expanded simply because the long-term vision is broad. P0 remains the minimum safe and useful sales-focused foundation; industry-specific packs, broad communication channels, advanced automation, and non-sales business suites remain staged.

DialNest is a sales-first business operating platform whose initial release brings together configurable CRM, call intelligence, AI-assisted customer work, and follow-up management. The first target users are sales-driven businesses in India. The underlying domain model and configuration system must remain industry-independent so the product can expand into other customer-facing and business workflows without creating separate product forks. The long-term ambition is a broader business operating platform; this does not mean every business function ships in the MVP. Employees primarily use an Android app; managers and administrators primarily use a web dashboard.

The MVP develops core CRM and call intelligence together around a complete lead-to-conversation-to-follow-up workflow. It supports regular SIM-call workflows only to the extent that permitted metadata and existing recordings are exposed by supported devices, plus a provider-dependent cloud telephony ingestion path. DialNest never promises that it can record every SIM call. It may synchronize recordings already created by a device only when the user explicitly authorizes access and supported mechanisms expose them. Manual import is the fallback. Cloud telephony recordings enter through validated provider APIs or webhooks. In-app VoIP is a later option.

AI autonomy is configurable per organization and action class. The product must show evidence behind insights, communicate uncertainty without false precision, preserve provenance, and apply organization-defined approval gates before consequential changes. The default launch posture is review-first for external communications and consequential record changes; the exact autonomy levels and permitted actions remain subject to product-owner approval. DialNest launches without charging customers; pricing and monetization are deferred and must not block launch.

### Vision

Become the operating workspace for customer-facing businesses: connect customer relationships, conversations, sales execution, team work, and business intelligence in one extensible platform. Start with sales-driven businesses in India, prove the core workflow, and expand through configurable modules rather than industry-specific product forks.

### Product principles

- Conversation data is useful only when it is linked to the right customer, owner, and next action.

- AI assists people with evidence and visible uncertainty; organizations choose its permitted autonomy.

- Consent, access, and compatibility are explicit. The product never claims universal SIM recording.

- Organizations control their structure and roles while strict tenant boundaries protect each organization’s data.

- A usable mobile employee experience and a capable web management experience are both first-release requirements.

- Industry flexibility comes from reusable domain concepts and configurable fields, stages, scorecards, and workflows rather than separate product forks.

- The long-term platform ambition is broader than the MVP. Release boundaries must protect a focused sales-first launch.

## 02. Problem, goals, and non-goals

### Problem statement

Sales-driven businesses often manage leads, customer context, conversations, and follow-up work across disconnected tools. Call notes are inconsistent, recordings may be scattered or inaccessible, leads are not always connected to opportunities, follow-ups are missed, and managers rely on manual review or incomplete activity metrics. DialNest must connect accessible conversation evidence to customer and sales workflows without assuming that every phone can record or expose SIM calls.

### Goals

- Provide a unified CRM and call intelligence workspace for sales-driven businesses in the initial Indian market.

- Keep the shared platform model configurable and industry-independent so additional sectors and business workflows can be added in later releases.

- Make it easy for employees to capture customer context, calls, outcomes, and next steps on Android.

- Give managers a web view of team activity, pipeline, coaching opportunities, and data quality.

- Convert authorized audio into transcripts and evidence-linked insights, with confidence cues and correction paths.

- Let organizations configure hierarchy, roles, AI autonomy, workflows, retention, and CRM vocabulary.

- Protect organization data through strict tenant isolation, least-privilege access, auditability, and controlled deletion.

- Launch India-first with localization readiness and jurisdiction-specific compliance review before expansion.

### Non-goals for v1.0

- Charging customers, subscriptions, payment collection, plan enforcement, or monetization experiments. Future commercial flexibility is desirable but is not a launch dependency.

- Universal Android SIM call recording, enabling or controlling OEM recorders, bypassing operating-system restrictions, or guaranteeing access to recordings.

- Replacing a phone dialer or requiring employees to place all calls through DialNest.

- In-app VoIP calling in the initial release.

- A full ERP, accounting/finance suite, inventory/warehouse management system, marketing automation suite, customer support ticketing system, or HRIS in the initial release. These are not implied by the long-term business operating platform ambition and would require separate product decisions.

- Autonomous AI decisions that create external commitments, send customer communications, or materially change customer/employee records without configured authorization.

- Country-specific legal conclusions. Legal and compliance obligations require qualified, jurisdiction-specific review.

- Locking product requirements to a technology stack, cloud, database, AI model, or telephony provider.

## 03. Market, personas, and organization model

### Target market

India is the initial market. The initial go-to-market focus is sales-driven businesses and teams. Candidate discovery segments include real estate, education and coaching, insurance and financial sales, automobile dealerships, B2B sales, retail/distribution, and other service businesses with structured lead and follow-up processes. These are candidate segments, not a commitment to launch every industry-specific workflow at once. The first pilot segment and organization-size range remain open decisions.

The product architecture must remain industry-independent through configurable fields, pipelines, hierarchy, terminology, scorecards, and workflows. Additional industries and broader business operating capabilities are staged expansions, not MVP promises. Commercial packaging and tiers are deferred.

### Personas

| Persona                    | Primary need                                                                                    | Typical outcomes                                                       |
|----------------------------|-------------------------------------------------------------------------------------------------|------------------------------------------------------------------------|
| Owner / organization admin | Set up the organization, structure, policies, access, and integrations.                         | A secure workspace aligned to the company’s teams and operating rules. |
| Custom-role administrator  | Adapt permissions to internal responsibilities without granting broad admin access.             | Safe delegation with clear privilege boundaries.                       |
| Manager / team lead        | See team activity and pipeline, inspect calls, coach fairly, and unblock follow-ups.            | Timely coaching and reliable execution.                                |
| Sales employee / agent     | Work leads, capture calls and notes, and know the next best action.                             | Less duplicate entry and fewer missed commitments.                     |
| Analyst                    | Build trustworthy views across authorized CRM and conversation data.                            | Consistent definitions and exportable analysis.                        |
| Platform Super Admin       | Operate the service and support organizations without routine access to their business content. | Safe platform-level administration with auditable, limited access.     |
| Integration / system actor | Exchange authorized records and report processing or delivery outcomes.                         | Reliable, scoped, observable system-to-system work.                    |

### Roles and access model

Predefined roles are provided as sensible starting points; organizations can create custom roles. Role names alone do not grant access: each permission must be explicit and scoped. Access scope may include self, assigned records, team, configured hierarchy, or organization-wide data. Sensitive actions such as exports, retention changes, recording access, role administration, and AI autonomy changes require separately configurable permissions and audit records.

| Role                     | Default responsibility                                                            | Guardrails                                                                                                                          |
|--------------------------|-----------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------|
| Platform Super Admin     | Platform health, organization lifecycle support, global configuration.            | No routine access to tenant business content; exceptional support access must be approved, time-limited, reason-coded, and audited. |
| Organization owner       | Owns organization membership and top-level settings.                              | Can appoint admins and transfer ownership through a controlled process.                                                             |
| Organization admin       | Manages users, structure, CRM configuration, policies, and integrations.          | Cannot cross tenant boundaries; sensitive permissions may be delegated or withheld.                                                 |
| Custom-role admin        | Creates and maintains approved custom roles.                                      | Cannot grant permissions the actor does not hold; cannot escalate beyond authorized scope.                                          |
| Manager / team lead      | Views and manages records within assigned hierarchy; coaching and team reporting. | No access outside assigned scope unless separately granted.                                                                         |
| Sales employee / agent   | Own records, assigned leads, calls, tasks, and allowed team collaboration.        | No unrestricted team exports or policy administration by default.                                                                   |
| Analyst                  | Views authorized datasets and reporting dimensions.                               | Exports are permissioned; recording/audio access is not implied by analytics access.                                                |
| Integration/system actor | Performs named, scoped machine actions.                                           | Credential, data scope, expiration/rotation, and audit ownership are explicit.                                                      |

### Organization model

A tenant is one organization and its isolated workspace. Each organization can define a configurable hierarchy of business units, regions, branches, teams, and reporting relationships. The hierarchy may vary by organization and may be adjusted without changing the meaning of tenant isolation. A person may hold more than one role or team assignment when policy permits; effective permissions are the union of explicitly granted, non-conflicting permissions, subject to deny rules and scope limits. The owner/admin defines the organization’s conventions and policies.

Joining paths: self-registration and invitation-based joining. Employee intake: manual creation, invitations, bulk CSV/Excel import, and future HR integrations. Self-registration never grants access to an existing organization’s data without an authorized membership process.

## 04. Product scope and module definitions

| Module                                   | What it enables                                                                                                                                                        | Primary users                           |
|------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------|
| Platform and organization administration | Tenant lifecycle, organization setup, settings, membership, hierarchy, roles, policies.                                                                                | Super Admin, owner, admins              |
| Onboarding and mobile setup              | Account joining, team setup, permissions education, device compatibility, recording sync choices.                                                                      | Admins, employees                       |
| CRM                                      | Contacts, leads, configurable pipelines, ownership, activities, tasks, follow-ups, history.                                                                            | Employees, managers, analysts           |
| Call and recording management            | SIM metadata where permitted, authorized accessible recording sync, manual import, provider ingestion, matching, lifecycle.                                            | Employees, managers, integration actors |
| Transcription and AI intelligence        | Transcripts, summaries, structured insights, confidence/evidence, corrections, approval and autonomy controls.                                                         | Employees, managers, analysts           |
| Coaching and scorecards                  | Configurable evaluation criteria, examples, coaching feedback, employee visibility and review.                                                                         | Managers, employees                     |
| Analytics                                | Pipeline, activity, call processing, follow-up, outcomes, team comparisons, filters, exports.                                                                          | Managers, owners, analysts              |
| Workflow automation                      | Configurable triggers, conditions, actions, approvals, schedules, and failure visibility.                                                                              | Admins, managers                        |
| Integrations and notifications           | Cloud telephony, future HR, authorized CRM/data exchange, delivery preferences and alerts.                                                                             | Admins, system actors, users            |
| Customer communication hub (staged)      | A unified workspace for supported customer communication channels such as WhatsApp Business, email, and SMS, subject to provider access, policy, and release approval. | Employees, managers, admins             |
| Privacy and governance                   | Consent/authorization records, access controls, retention, deletion, audit, data subject operations.                                                                   | Admins, authorized privacy roles        |

### Product ambition versus MVP boundary

DialNest is intended to grow into a broader Business Operating Platform. In product terms, this means a shared workspace and extensible foundation for customer relationships, sales execution, conversations, team work, automations, communications, and business intelligence. It does not mean that accounting, payroll, inventory, ERP, HR, or every industry-specific process is included in the first release. Each additional business capability must have a defined user problem, owner, data model, permissions, integrations, release priority, and acceptance criteria before it becomes committed scope. The initial product must prove the sales-first customer lifecycle before broadening into adjacent operating domains.

## 05. Priorities and release boundaries

| Priority | Definition                                                                                                                           | Release expectation                |
|----------|--------------------------------------------------------------------------------------------------------------------------------------|------------------------------------|
| P0       | Required for a safe, usable initial release. Absence prevents core use or creates unacceptable privacy, access, or operational gaps. | MVP / first release                |
| P1       | High-value capability that improves adoption, scale, or effectiveness; a workable P0 experience exists without it.                   | Early post-launch / staged rollout |
| P2       | Advanced, optional, or expansion capability that can follow once core use is proven.                                                 | Later roadmap                      |

MVP boundary: organization onboarding; configurable hierarchy and RBAC; Android employee setup and capability-bounded recording access with manual import; web management; sales-first CRM primitives (leads, contacts, accounts/companies, opportunities/deals, pipeline, activities, tasks and follow-ups); permitted call metadata where supported; eligible recording ingestion and lifecycle; transcription and evidence-linked AI summaries with uncertainty cues; basic role-scoped analytics; in-product notifications; audit, retention/deletion controls; and strict tenant isolation. The MVP must complete the lead-to-call-to-insight-to-follow-up journey for the selected pilot cohort.

Cloud telephony is an optional, provider-dependent ingestion path, not a general P0 launch dependency or a promise of broad provider coverage. The default P0 product must remain usable through authorized supported-device recording access and manual import. A cloud-telephony connector becomes a pilot-specific P0 dependency only when the selected pilot explicitly requires it and a provider path has been selected, access/commercial terms validated, and the end-to-end event/recording flow tested. Otherwise it remains P1/deferred and must not be represented as launch-ready. Configurable multi-step automation, coaching/scorecards, broad provider coverage, dedicated territory planning, customer messaging channels, and advanced analytics are staged after P0.

P1/P2 items may be progressively enabled. In-app VoIP, deep HRIS integrations, advanced cross-workspace analytics, broad provider catalogs, advanced automation, international localization, and billing are outside P0 unless subsequently approved.

## 06. Functional requirements

Every requirement has a stable identifier. P0/P1/P2 indicates priority as defined above. “AC” references a user-story acceptance criterion in Section 07; criteria are representative validation outcomes and do not prescribe implementation.

| ID           | Pri. | Requirement                                                                                                                                                                                          | Story  |
|--------------|------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------|
| FR-ADM-001   | P0   | Create and manage tenant organizations with a clear lifecycle state and accountable owner.                                                                                                           | US-001 |
| FR-ADM-002   | P0   | Allow Super Admin platform operations without routine tenant content access; support audited exceptional access.                                                                                     | US-001 |
| FR-ADM-003   | P0   | Allow owners/admins to configure organization identity, locale, time zone, and workspace defaults.                                                                                                   | US-002 |
| FR-ONB-001   | P0   | Support both self-registration and invitation-based joining while requiring verified membership authorization.                                                                                       | US-002 |
| FR-ONB-002   | P0   | Allow admins to add employees manually, invite them, and import CSV/Excel with preview, validation, and error reporting.                                                                             | US-003 |
| FR-ONB-003   | P1   | Support future HR system integration without requiring it for launch.                                                                                                                                | US-025 |
| FR-ORG-001   | P0   | Allow an organization to configure hierarchy units and manager/reporting relationships.                                                                                                              | US-004 |
| FR-RBAC-001  | P0   | Provide predefined roles plus custom roles assembled from explicit permissions and scopes.                                                                                                           | US-005 |
| FR-RBAC-002  | P0   | Prevent privilege escalation and enforce least-privilege scope on records and actions.                                                                                                               | US-005 |
| FR-RBAC-003  | P0   | Allow permissions for sensitive actions, including export, audio, role changes, retention, and AI autonomy, to be separately controlled.                                                             | US-005 |
| FR-MOB-001   | P0   | Provide an Android-first employee setup flow that explains capabilities, limitations, and requested access before authorization.                                                                     | US-006 |
| FR-MOB-002   | P0   | Assess and communicate whether the device exposes recordings through supported mechanisms.                                                                                                           | US-006 |
| FR-MOB-003   | P0   | Let users explicitly authorize access to existing recordings where supported, and revoke that authorization.                                                                                         | US-006 |
| FR-CALL-001  | P0   | Capture permitted call metadata and SIM context when exposed and authorized, while marking unavailable fields as unavailable.                                                                        | US-007 |
| FR-CALL-002  | P0   | Never claim universal recording or independently record regular SIM calls.                                                                                                                           | US-006 |
| FR-CALL-003  | P0   | Offer manual file import when automatic synchronization is unavailable or not authorized.                                                                                                            | US-008 |
| FR-CALL-004  | P0   | Detect duplicate uploads and prevent duplicate processing while preserving a clear user-visible outcome.                                                                                             | US-008 |
| FR-CALL-005  | P0   | Associate recordings to calls only when matching evidence is sufficient; allow review or correction for uncertain matches.                                                                           | US-009 |
| FR-CALL-006  | P0   | Represent call and recording states from availability through processing, completion, failure, deletion, or retention expiry.                                                                        | US-009 |
| FR-CTI-001   | P1\* | Define and support authorized cloud telephony ingestion through provider APIs/webhooks when a provider path is selected and validated; no specific vendor or universal provider coverage is implied. | US-010 |
| FR-CTI-002   | P0   | Identify provider event duplicates, outages, invalid payloads, and delayed deliveries with recoverable status.                                                                                       | US-010 |
| FR-AI-001    | P0   | Produce transcripts for eligible recordings with speaker/time cues when available and a visible processing state.                                                                                    | US-011 |
| FR-AI-002    | P0   | Provide call summaries and structured insights with links to supporting transcript/audio evidence where available.                                                                                   | US-012 |
| FR-AI-003    | P0   | Expose confidence or uncertainty and avoid presenting low-confidence extraction as verified fact.                                                                                                    | US-012 |
| FR-AI-004    | P0   | Allow authorized users to correct transcripts and CRM extraction; preserve correction provenance.                                                                                                    | US-011 |
| FR-AI-005    | P0   | Let organizations configure AI autonomy and approval requirements by action type.                                                                                                                    | US-013 |
| FR-AI-006    | P0   | Require configured approval before AI sends external messages or makes consequential CRM changes; support review, edit, approve, reject, and audit.                                                  | US-013 |
| FR-AI-007    | P1   | Suggest next-best actions, objections, intent, commitments, risks, and coaching opportunities with evidence and confidence.                                                                          | US-012 |
| FR-CRM-001   | P0   | Create, view, update, search, and archive contacts and leads with configurable fields.                                                                                                               | US-014 |
| FR-CRM-002   | P0   | Support configurable lead stages/pipelines, ownership, reassignment, and stage history.                                                                                                              | US-014 |
| FR-CRM-003   | P0   | Show a customer timeline combining authorized calls, notes, tasks, and stage changes.                                                                                                                | US-015 |
| FR-CRM-004   | P0   | Create tasks and follow-ups manually and from approved AI suggestions.                                                                                                                               | US-015 |
| FR-CRM-005   | P0   | Detect likely duplicate contacts/leads and provide a review/merge path with history preserved.                                                                                                       | US-014 |
| FR-CRM-006   | P0   | Create and manage account/company records and link multiple relevant contacts, leads, and opportunities while preserving relationship history.                                                       | US-014 |
| FR-CRM-007   | P0   | Create and manage opportunities/deals linked to customer records, with owner, configurable stage, stage history, and optional amount/expected close date when known.                                 | US-014 |
| FR-CRM-008   | P0   | Allow authorized users to create customer notes and activity entries with actor, timestamp, source, and customer association.                                                                        | US-015 |
| FR-COACH-001 | P1   | Allow managers to define scorecards and evaluate calls with evidence-supported criteria.                                                                                                             | US-016 |
| FR-COACH-002 | P1   | Provide employees access to appropriate feedback and a way to acknowledge or respond.                                                                                                                | US-016 |
| FR-AN-001    | P0   | Provide role-scoped dashboards for pipeline, activity, follow-ups, call processing, and outcomes.                                                                                                    | US-017 |
| FR-AN-002    | P1   | Allow authorized analysts to filter, compare, and export scoped reports with period and metric definitions.                                                                                          | US-017 |
| FR-AN-003    | P0   | Distinguish missing, unavailable, estimated, and measured data; show freshness and scope.                                                                                                            | US-017 |
| FR-WF-001    | P1   | Allow admins to configure workflows using business events, conditions, actions, and optional approval steps.                                                                                         | US-018 |
| FR-WF-002    | P1   | Show workflow execution status and actionable failure reasons; avoid silent repeated side effects.                                                                                                   | US-018 |
| FR-NOT-001   | P0   | Notify users of assigned work, approvals, processing outcomes, and policy-relevant status using configurable channels/preferences.                                                                   | US-019 |
| FR-INT-001   | P1\* | Let admins configure scoped cloud telephony connections and view connection health for the validated provider path selected for a pilot.                                                             | US-010 |
| FR-INT-002   | P1   | Provide documented data import/export and integration controls for approved external systems.                                                                                                        | US-025 |
| FR-GOV-001   | P0   | Record material authentication, authorization, data access, export, policy, AI action, and administrative events in an audit trail.                                                                  | US-020 |
| FR-GOV-002   | P0   | Support organization-configured retention rules and user/admin deletion requests with visible status and completion evidence.                                                                        | US-020 |
| FR-GOV-003   | P0   | Apply tenant isolation to records, media, search, analytics, exports, and background/system actions.                                                                                                 | US-021 |
| FR-GOV-004   | P0   | Honor revocation of recording access and prevent new sync until authorization is restored.                                                                                                           | US-006 |
| FR-GOV-005   | P0   | Support data minimization, access review, and privacy notices appropriate to the organization and jurisdiction.                                                                                      | US-020 |
| FR-OPS-001   | P0   | Track tenant-scoped recording duration/size, processing state, retries, and AI operations for operational support and pilot measurement; access is permissioned.                                     | US-026 |
| FR-OPS-002   | P0   | Apply configurable upload/processing safeguards and explain delays or rejections to affected users; limits are set through pilot validation.                                                         | US-026 |
| FR-OPS-003   | P1   | Provide permissioned tenant-level usage and estimated service-cost reporting without implying customer billing.                                                                                      | US-026 |
| FR-OPS-004   | P1   | Alert authorized operators to unusual usage, repeated failures, capacity pressure, or provider backlog.                                                                                              | US-026 |

## 07. Role-based user stories and acceptance criteria

Stories are intentionally outcome-focused. Dependencies list roles, permissions, or adjacent capabilities required for a valid experience. All IDs are unique. Each AC uses Given/When/Then and can be validated without prescribing implementation.

### US-001 — Platform administration (P0)

Role: Platform Super Admin \| Dependencies: PERM: platform organization administration; support access; audit.

User story: As a platform Super Admin, I want to manage organization lifecycle and platform support access, so that the service can be operated safely.

Acceptance criteria

1.  Given an organization exists, when I change its lifecycle state, then the state and actor are recorded and tenant users see the correct access outcome.

2.  Given tenant content support is needed, when exceptional access is requested, then reason, approver, scope, and time limit are recorded and access is visible in audit history.

### US-002 — Organization onboarding (P0)

Role: Owner / self-registering business admin \| Dependencies: PERM: organization creation or invitation acceptance; identity verification.

User story: As an organization owner, I want to create or join a workspace through self-registration or invitation, so that my team can start in an authorized tenant.

Acceptance criteria

1.  Given I self-register, when I complete the required verification, then I enter a new isolated workspace or a clearly pending setup state.

2.  Given I accept an invitation, when it is valid and intended for me, then I join only the specified organization with the invited role and scope.

### US-003 — Employee onboarding (P0)

Role: Organization admin \| Dependencies: PERM: user administration; import.

User story: As an organization admin, I want to add people manually, by invitation, or in bulk, so that onboarding fits my team size.

Acceptance criteria

1.  Given a CSV/Excel file contains valid and invalid rows, when I preview the import, then DialNest identifies row-level issues before committing.

2.  When I confirm valid rows, then accounts/memberships are created once and skipped/error rows are downloadable or reviewable.

### US-004 — Hierarchy (P0)

Role: Organization admin \| Dependencies: PERM: hierarchy administration.

User story: As an organization admin, I want to configure teams and reporting lines, so that access and reporting reflect how we operate.

Acceptance criteria

1.  Given my organization structure changes, when I save a new hierarchy assignment, then affected users and reports reflect the new scope and the change is auditable.

2.  Given a user has no assigned team, when scoped reporting is viewed, then that user is not silently included in an unrelated team.

### US-005 — RBAC (P0)

Role: Custom-role admin \| Dependencies: PERM: role administration within granted ceiling.

User story: As a custom-role admin, I want to define roles from permissions and scopes, so that responsibilities can be delegated safely.

Acceptance criteria

1.  Given I create a role, when I grant a permission I do not possess, then DialNest rejects the escalation.

2.  Given a user’s role scope excludes a record, when the user requests it, then access is denied consistently and recorded where required.

### US-006 — Android setup and compatibility (P0)

Role: Sales employee \| Dependencies: PERM: employee setup; explicit device authorization; Android compatibility.

User story: As a sales employee, I want setup to explain supported call data access and let me authorize accessible recordings, so that I understand what DialNest can sync on my device.

Acceptance criteria

1.  Given a device exposes no supported recording location, when setup completes, then DialNest says recording sync is unavailable and offers manual import.

2.  Given authorization is revoked, when synchronization is attempted, then no new recording is accessed and setup explains how to restore access.

### US-007 — SIM call metadata (P0)

Role: Sales employee \| Dependencies: PERM: permitted call metadata access; CRM.

User story: As a sales employee, I want permitted call metadata associated with my work, so that I can connect calls to customer records.

Acceptance criteria

1.  Given call metadata is available and authorized, when a call is completed, then available fields appear with the correct time and SIM context.

2.  Given a field is unavailable or permission is denied, then DialNest labels it unavailable and does not fabricate a value.

### US-008 — Recording import (P0)

Role: Sales employee \| Dependencies: PERM: recording upload; tenant storage; consent/policy notice.

User story: As a sales employee, I want to import an existing recording manually, so that I can process a useful call when automatic sync is unavailable.

Acceptance criteria

1.  Given I select a supported audio file, when import completes, then DialNest shows the recording status and lets me associate it with a call or CRM record.

2.  Given the same file is submitted twice, when duplicate detection identifies it, then a duplicate process is not started and I receive a clear link to the existing item.

### US-009 — Recording management (P0)

Role: Sales employee / manager \| Dependencies: PERM: scoped call/recording view; correction where granted.

User story: As an authorized user, I want to review recording-to-call matches and processing state, so that incorrect or failed associations can be resolved.

Acceptance criteria

1.  Given match evidence is low, when DialNest presents the recording, then it marks the association uncertain and asks for review.

2.  Given processing fails or audio is poor, when the status is shown, then the reason and available retry/correction path are visible without claiming a successful transcript.

### US-010 — Cloud telephony (pilot-gated; P1 by default, pilot-specific P0 only when validated)

Role: Integration/system actor and admin \| Dependencies: PERM: integration administration; scoped provider credentials; integration actor.

User story: As an admin, I want recordings and events from a selected, validated cloud telephony provider ingested reliably, so that supported cloud calls enter the same customer workflow. This story is enabled for a pilot only after the provider path is validated; otherwise the pilot uses the approved device/manual-import paths.

Acceptance criteria

1.  Given a provider event is delivered twice, when DialNest processes it, then duplicate side effects are avoided.

2.  Given provider connectivity is interrupted, when ingestion resumes, then delayed items are identifiable and recoverable, with connection health visible to admins.

### US-011 — Transcription (P0)

Role: Sales employee \| Dependencies: PERM: transcript access/edit; eligible recording.

User story: As a sales employee, I want an editable transcript for eligible calls, so that I can verify what was said and correct errors.

Acceptance criteria

1.  Given audio is intelligible enough, when transcription finishes, then the transcript is linked to the recording and processing status.

2.  Given a phrase is uncertain, then uncertainty is marked where possible; a correction records who changed it and when.

### US-012 — AI insights (P0)

Role: Sales employee / manager \| Dependencies: PERM: AI insights; transcript/evidence access.

User story: As a user, I want a concise call summary and structured insights with evidence and confidence, so that I can act without treating guesses as facts.

Acceptance criteria

1.  Given a summary is generated, when I inspect a claim, then I can view supporting transcript evidence where available.

2.  Given confidence is below the configured threshold, then the insight is labeled uncertain and is not represented as verified customer intent or commitment.

### US-013 — AI autonomy (P0)

Role: Organization owner/admin \| Dependencies: PERM: AI policy administration; approval permissions.

User story: As an organization admin, I want to configure AI autonomy by action, so that AI assistance matches our review policy.

Acceptance criteria

1.  Given an action requires approval, when AI proposes it, then the action remains pending until an authorized person approves, edits, rejects, or expires it.

2.  Given an action is authorized for automation, when it runs, then the action, input evidence, policy, and outcome are auditable.

### US-014 — CRM pipeline (P0)

Role: Sales employee \| Dependencies: PERM: scoped CRM create/read/update; configurable pipeline.

User story: As a sales employee, I want to manage leads, contacts, and pipeline stages, so that customer work has a clear owner and status.

Acceptance criteria

1.  Given a likely duplicate is entered, when DialNest detects it, then it proposes review rather than silently creating or merging records.

2.  Given a lead changes stage or owner, then the timeline preserves the change and authorized reports update.

### US-015 — Customer follow-up (P0)

Role: Sales employee \| Dependencies: PERM: task management; CRM access; optional AI suggestion approval.

User story: As a sales employee, I want to create follow-up tasks from customer activity, so that commitments become visible work.

Acceptance criteria

1.  Given a call summary suggests a next step, when I accept it, then a task is created with owner, due date if known, source, and linked customer.

2.  Given no due date was stated, then DialNest does not invent one and asks the user or leaves it unset.

### US-016 — Scorecards and coaching (P1)

Role: Manager / employee \| Dependencies: PERM: scoped recording/transcript access; scorecard administration; coaching.

User story: As a manager, I want to review calls against a transparent scorecard and share evidence-based coaching, so that feedback is consistent and actionable.

Acceptance criteria

1.  Given a scorecard criterion is rated, when the manager saves feedback, then the rating is linked to evidence or explicitly marked as managerial judgment.

2.  Given an employee receives feedback, then the employee can view it and acknowledge or respond where policy permits.

### US-017 — Analytics (P0)

Role: Analyst / manager \| Dependencies: PERM: analytics scope; export permission separately.

User story: As an analyst, I want role-scoped metrics with clear definitions and freshness, so that I can make decisions from trustworthy data.

Acceptance criteria

1.  Given a metric is displayed, then its period, scope, and definition are discoverable.

2.  Given a value depends on unavailable data, then the dashboard labels the gap and does not imply zero activity.

3.  Given an export is requested beyond my scope, then it is denied.

### US-018 — Workflow automation (P1)

Role: Organization admin \| Dependencies: PERM: workflow administration; action-specific permissions.

User story: As an organization admin, I want to configure event-based workflow actions with approvals, so that repeatable work is handled consistently.

Acceptance criteria

1.  Given a workflow action can affect a customer externally, when approval is required, then it pauses for review.

2.  Given an action fails, then the run shows status and reason and retrying does not create duplicate side effects.

### US-019 — Notifications (P0)

Role: All user roles \| Dependencies: PERM: notification preferences; channel availability.

User story: As a user, I want relevant notifications for work, approvals, and processing outcomes, so that I can respond at the right time.

Acceptance criteria

1.  Given a task or approval is assigned, then the intended user receives a notification according to their settings.

2.  Given a channel is unavailable or disabled, then DialNest retains the in-product status and does not report delivery success.

### US-020 — Privacy and audit (P0)

Role: Organization owner/admin \| Dependencies: PERM: privacy administration; audit read.

User story: As an authorized privacy administrator, I want to govern access, retention, and deletion, so that data handling is accountable.

Acceptance criteria

1.  Given a retention rule expires an item, then the item follows the configured deletion/hold outcome and the status is auditable.

2.  Given deletion is requested, then the requester can see pending, completed, or blocked status and the reason where allowed.

### US-021 — Tenant isolation (P0)

Role: Any tenant user / system actor \| Dependencies: PERM: authenticated tenant membership; scoped system action.

User story: As an organization user, I want every DialNest surface to isolate tenant data, so that I can only access information authorized within my organization.

Acceptance criteria

1.  Given a user or system actor requests another tenant’s record, media, search result, report, or export, then access is denied and no content leaks through metadata or error details.

2.  Given a background job handles tenant data, then its outcome remains bound to the originating tenant.

### US-022 — Mobile call list (P1)

Role: Sales employee \| Dependencies: PERM: call metadata view; CRM assignment.

User story: As a sales employee, I want to review calls that lack recordings and attach a relevant CRM lead, so that call activity still informs follow-up.

Acceptance criteria

1.  Given a call has no accessible recording, when I open it, then DialNest still allows permitted metadata review and CRM association.

2.  Given identity matching is uncertain, then the app asks me to choose rather than linking silently.

### US-023 — Recording deletion (P0)

Role: Authorized user/admin \| Dependencies: PERM: deletion request; retention/hold policy.

User story: As an authorized user, I want to request deletion of a recording and its derived content, so that lifecycle controls apply consistently.

Acceptance criteria

1.  Given deletion is permitted, when requested, then the lifecycle status covers source recording, transcript, summaries, and dependent artifacts as policy defines.

2.  Given a legal or organizational hold blocks deletion, then the item is restricted as required and the requester receives an allowed explanation.

### US-024 — Low-confidence review (P0)

Role: Employee / manager \| Dependencies: PERM: insight review; CRM edit where applicable.

User story: As a reviewer, I want uncertain AI output routed for correction or confirmation, so that low-quality audio does not create false CRM facts.

Acceptance criteria

1.  Given audio quality or model confidence is below the organization threshold, then proposed fields remain suggestions and are excluded from verified metrics until reviewed.

### US-025 — Integrations and future HR (P1)

Role: Organization admin / integration actor \| Dependencies: PERM: integration admin; external-system authorization.

User story: As an admin, I want scoped integrations with visible health and data ownership, so that approved systems can exchange necessary information.

Acceptance criteria

1.  Given an integration loses authorization, then syncing pauses and the admin is notified.

2.  Given HR integration is not configured, then manual, invitation, and CSV/Excel onboarding remain available.

### US-026 — Operational usage safeguards (P0)

Role: Platform operations / authorized organization admin \| Dependencies: PERM: usage visibility; upload/processing policy.

User story: As an authorized operator, I want to see and safely limit recording and AI workload, so that the service remains supportable during the no-charge pilot.

Acceptance criteria

1.  Given a recording is accepted, when it is processed, then its tenant-scoped duration/size, processing status, and retry count are visible to authorized operators without exposing content unnecessarily.
2.  Given a configured capacity safeguard is reached, when new work is delayed or rejected, then the user receives a clear status and next step, and the event is visible to authorized operators.
3.  Given an authorized operator reviews usage, when tenant-level usage or estimated service-cost reporting is enabled, then the report shows its period, included workload, calculation basis, and access scope.
4.  Given an operational threshold is crossed, when an alert is generated, then it identifies the affected workload/provider and actionable next step without exposing unnecessary customer content.

## 08. Key user journeys and business rules

### Journey A: organization setup

1.  Owner self-registers or accepts an invitation and confirms identity.

2.  Workspace is created or membership is authorized; tenant boundary is established.

3.  Admin sets locale, teams/hierarchy, roles, pipeline, privacy notices, retention defaults, and AI approval policy.

4.  Employees are added manually, by invitation, or through CSV/Excel; invalid import rows are reviewed.

5.  Each employee completes Android setup and chooses whether to authorize supported recording access.

### Journey B: regular SIM call to CRM follow-up

1.  Employee places a call in the device’s normal dialer. DialNest does not independently record the SIM call.

2.  Where permitted and available, DialNest receives call metadata and can look for an existing recording only after explicit authorization.

3.  If the recording is unavailable, inaccessible, or not authorized, the call remains usable as metadata where permitted and manual import is offered.

4.  Recording is matched to the call only when evidence is sufficient; ambiguous matches require review.

5.  Eligible audio is transcribed; AI summary and insights include evidence and confidence.

6.  User verifies suggestions, links or corrects the CRM record, and creates/approves follow-up work.

### Journey C: cloud telephony

1.  Admin configures an approved provider connection and scope.

2.  Provider event and recording are received through provider API/webhook, with idempotent handling.

3.  DialNest links the call to the appropriate employee and CRM record when evidence supports it.

4.  Processing status, transcript, insights, and downstream tasks follow the same consent, confidence, approval, and audit rules as other recordings.

### Journey D: manager coaching

1.  Manager opens a team-scoped dashboard and selects a call or scorecard.

2.  Manager reviews evidence and separates observed evidence from judgment.

3.  Manager shares coaching; employee can view and respond according to policy.

4.  Reporting reflects scope and freshness, and does not treat missing data as zero performance.

### Core business rules

| Rule  | Behavior                                                                                                      |
|-------|---------------------------------------------------------------------------------------------------------------|
| BR-01 | Tenant membership is explicit; self-registration does not imply membership in an existing organization.       |
| BR-02 | An actor may grant only permissions within their own administrative ceiling and scope.                        |
| BR-03 | Recording access is purpose-limited, explicitly authorized, revocable, and subject to device/OS availability. |
| BR-04 | DialNest never promises automatic recording or access for all Android devices.                                |
| BR-05 | Manual import is available as a fallback; cloud telephony ingestion is provider-dependent.                    |
| BR-06 | A call-recording association is labeled uncertain when match evidence is insufficient.                        |
| BR-07 | AI-derived facts remain suggestions until confidence and applicable review policy permit use.                 |
| BR-08 | External communications and consequential CRM actions obey organization autonomy/approval settings.           |
| BR-09 | Duplicate ingestion is idempotent from the user’s perspective; no duplicate task/message is emitted.          |
| BR-10 | Deletion, retention, holds, and derived artifacts follow an organization-visible lifecycle policy.            |
| BR-11 | Missing or inaccessible source data is represented as unavailable, never as zero or confirmed absence.        |
| BR-12 | Every material admin, export, access, AI execution, and lifecycle action is attributable and auditable.       |

## 09. UX, platform, AI, and call lifecycle requirements

### Platform experience

| Surface                  | Requirements                                                                                                                                                                                                       |
|--------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Android employee app     | Mobile-first; fast one-handed lead/call/task flows; clear offline/failed-sync status; plain-language permissions; accessible manual import; battery/data-conscious sync preferences; accessible text and controls. |
| Web management dashboard | Web-first for owners/managers/analysts; configurable hierarchy and roles; efficient tables and filters; clear tenant/scope context; responsive critical admin flows.                                               |
| Shared experience        | Consistent concepts and statuses across Android and web; visible timestamps/time zones; localization-ready strings; empty/loading/error states that explain next steps.                                            |

### Android compatibility and authorization

Setup must assess whether the device exposes an existing recording through supported mechanisms. It must explain what is requested, why it is needed, and that availability varies by device, dialer, operating-system version, settings, and applicable platform restrictions. A user’s authorization allows only the access granted by the system and device. This is not, by itself, proof that all call participants were notified or that recording the conversation is lawful. Product access authorization, participant notice/consent, provider recording configuration, and the organization’s lawful basis are separate concerns and must be reviewed independently. DialNest must not attempt to circumvent OS or distribution restrictions. Unsupported devices, absent files, revoked permissions, and inaccessible folders receive clear status and manual import guidance.

### Call and recording lifecycle

| Stage               | Expected product behavior                                                                                   |
|---------------------|-------------------------------------------------------------------------------------------------------------|
| Call observed       | Capture only metadata available through permitted mechanisms; record provenance and unavailable fields.     |
| Recording candidate | Identify the source (authorized device import, manual import, or cloud provider) and authorization context. |
| Matching            | Use available evidence; show confidence/status; ambiguous records await user review.                        |
| Upload/ingestion    | Show queued, transferring, retrying, complete, or failed states; detect duplicates.                         |
| Processing          | Show transcription and analysis stages independently; explain failure and retry eligibility.                |
| Review and use      | Link summaries to evidence; allow correction; gate CRM writes and external actions per policy.              |
| Retention/deletion  | Apply retention, deletion, hold, and derived-data rules; show auditable completion state.                   |

### AI quality and autonomy

Organization policy must define AI autonomy by action class: (1) read-only analysis and recommendations, (2) internal drafts and CRM suggestions, (3) approved CRM/task updates, and (4) external actions such as customer messaging. Each level is configurable and can require review. The product should default to review before external actions and consequential record changes (recommendation). Turning on automation must be explicit, permissioned, and auditable.

- Summaries, extracted entities, commitments, objections, intent, and suggested tasks show supporting evidence where available.

- Confidence/uncertainty is communicated at the insight or field level when it can be meaningfully assessed. Do not display an uncalibrated model probability as if it were a statistically reliable confidence score. Low evidence quality, language mismatch, or uncertain extraction triggers review rather than silent acceptance.

- Users can correct transcripts and structured outputs; corrections retain provenance and must not be presented as original source content.

- Poor audio, language mismatch, overlapping speakers, missing context, and processing failures are surfaced as limitations.

- AI is not represented as a legal/compliance decision-maker, and generated text must be reviewable before external use.

- No model or AI vendor is selected by this PRD.

## 10. Analytics, workflows, integrations, and notifications

### Analytics

Launch reporting should cover lead/pipeline movement, calls and accessible recordings, task completion and overdue follow-ups, processing success/failure, and team activity. Each measure must show its definition, date range, hierarchy scope, and freshness. Users must be able to distinguish a true zero from unavailable or incomplete source data. Exports require a separate permission and should be audit logged. Performance comparisons should disclose scope and avoid implying that recording availability equals employee performance.

### Workflow automation

P1 workflows may respond to defined CRM or processing events, apply conditions, and perform permitted actions such as creating an internal task or sending an in-product notification. External actions and consequential updates require the configured approval policy. Workflows need an owner, enabled/disabled state, execution history, failure status, and duplicate-side-effect protection. No code-level or vendor-specific workflow engine is prescribed.

### Integrations

P0 does not require a cloud-telephony integration by default. A provider connector is enabled for a pilot only when the pilot depends on it and the provider path has been selected and validated. Otherwise, cloud telephony remains staged. Any approved connector must use scoped credentials, provider API/webhook ingestion, idempotency, connection health, failure visibility, revocation behavior, and audit attribution. Manual CRM import/export and CSV/Excel onboarding provide initial interoperability. HR system integration is future scope. In-app VoIP is a later option.

### Notifications

P0 notifications cover invitations, assignments, overdue follow-ups, approval requests, call processing completion/failure, revoked authorization, and integration health where relevant. Users can manage preferences where appropriate. Failed delivery must not be shown as successful; the in-product record remains available.

## 11. Security, privacy, and data governance

DialNest handles customer contact data, employee activity, call metadata, audio, transcripts, and AI-derived insights. It must apply privacy by design and least privilege. The product must distinguish (a) an employee authorizing DialNest to access an existing recording, (b) the organization/provider’s authority and configuration to record a call, and (c) notice/consent or other lawful basis applicable to call participants. One must never be treated as a substitute for another. Applicable obligations depend on deployment, data subjects, call context, provider, and jurisdiction; qualified legal/compliance review is required before launch in each jurisdiction. This PRD does not state legal conclusions.

| Control area                | Product requirement                                                                                                                                                                                                                                     |
|-----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Tenant isolation            | Strict isolation for records, files/audio, search, derived data, analytics, exports, notifications, integration events, and background processing. Cross-tenant denial must not disclose existence or content.                                          |
| Identity and access         | Strong authentication and session controls are required; access is role- and scope-limited. Sensitive permissions are distinct. Custom roles cannot exceed the creator’s grant ceiling.                                                                 |
| Recording authorization     | Explain purpose and access; obtain explicit user authorization for accessible device recordings; provide revocation; do not bypass OS/Play restrictions. Provider-side recording/consent responsibilities require provider and legal review.            |
| Data minimization           | Collect only data needed for defined product purposes. Optional fields and sensitive access require a documented purpose and permission.                                                                                                                |
| Audit                       | Log material access, exports, role/policy changes, support access, AI actions, integration changes, and retention/deletion events with actor, tenant, time, action, and outcome.                                                                        |
| Retention and deletion      | Organizations configure policy within applicable legal and platform constraints. Retention covers source audio and derived transcript/summary/embeddings/exports as applicable. Holds and backup behavior require explicit product policy in TDD.       |
| Privacy requests            | Authorized users can initiate or track access, correction, and deletion workflows as product capabilities and jurisdictional review define.                                                                                                             |
| Data residency/localization | India-first localization includes language/locale readiness, Indian time zones and phone number formats, INR display readiness if ever needed, and regional operational review. Data residency requirements remain open for legal/product confirmation. |
| AI data governance          | Disclose that recordings may be transcribed/analyzed; limit access to outputs; record AI provenance; keep AI-derived information distinct from user-verified CRM facts.                                                                                 |
| Incident response           | Provide operational ability to identify, contain, investigate, and communicate security incidents under approved organizational and jurisdiction-specific procedures; details belong in the security/TDD plan.                                          |

## 12. Non-functional requirements

Targets below are recommended launch objectives where no explicit service target has been confirmed. They should be validated during design and pilot planning; they do not prescribe implementation.

| ID / area                     | Target or requirement                                                                                                                                                                                                           |
|-------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| NFR-001 Availability          | Recommendation: 99.5% monthly availability for core CRM and web management during the initial service period, excluding announced maintenance; set final SLOs before launch.                                                    |
| NFR-002 Responsiveness        | Recommendation: common CRM list/detail interactions should feel responsive on supported network conditions; proposed pilot target p95 at or below 3 seconds for agreed common views, excluding large exports and AI processing. |
| NFR-003 Processing visibility | All asynchronous import, ingestion, transcription, and analysis work has a user-visible status, timestamp, and actionable outcome.                                                                                              |
| NFR-004 Reliability           | Retryable failures can be retried without duplicate CRM tasks, notifications, or provider side effects.                                                                                                                         |
| NFR-005 Scalability           | Support growth from small teams to large organizations through staged capacity planning; numerical volume limits remain an open decision.                                                                                       |
| NFR-006 Security              | Protect data in transit and at rest, isolate tenants, enforce least privilege, and provide auditable access; detailed controls and assurance targets belong in TDD/security review.                                             |
| NFR-007 Privacy               | Support purpose limitation, authorization, revocation, correction, retention, deletion, and export controls consistent with organizational policy and applicable review.                                                        |
| NFR-008 Accessibility         | Web and Android experiences should support scalable text, screen readers, sufficient contrast, clear focus/selection states, and non-color status cues.                                                                         |
| NFR-009 Localization          | Support localization-ready UI, regional date/time/number formats, India phone formats, and future additional languages without hard-coded market assumptions.                                                                   |
| NFR-010 Compatibility         | Maintain an explicit supported Android/device compatibility policy and test matrix; unsupported capabilities must degrade gracefully.                                                                                           |
| NFR-011 Observability         | Admins and operators can distinguish product, provider, upload, transcription, and AI failures without exposing sensitive content unnecessarily.                                                                                |
| NFR-012 Portability           | Organizations can export authorized business records in usable formats; media export follows separately permissioned policy.                                                                                                    |
| NFR-013 Maintainability       | Product modules and configuration remain evolvable across industries without each customer requiring bespoke product forks.                                                                                                     |
| NFR-014 Data integrity        | User edits, AI suggestions, imported values, and verified values are distinguishable and provenance is preserved.                                                                                                               |

## 13. Success measures

Product success must be measured without assuming that every SIM call has an accessible recording. Establish pilot baselines before setting hard targets. Use organization-aware, privacy-reviewed aggregation and report data coverage.

| Measure group        | Candidate measures                                                                                                                                                    |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Activation           | Organizations completing setup; invite acceptance; employee onboarding completion; Android setup completion; time to first CRM record and first completed follow-up.  |
| CRM adoption         | Weekly active employees; leads with owner and next step; stage update completion; duplicate rate; overdue follow-up rate.                                             |
| Call intelligence    | Calls with usable metadata; accessible recording rate by device/provider cohort; upload success; transcription completion; match correction rate; processing latency. |
| AI quality and trust | Evidence coverage; low-confidence rate; user correction/acceptance/rejection rates; approval turnaround; sampled quality review; user-reported trust.                 |
| Business outcomes    | Pipeline movement, conversion, time-to-follow-up, and coaching engagement compared with an agreed baseline; avoid causal claims without study design.                 |
| Operational health   | Integration uptime, ingestion lag, failed/retried jobs, notification delivery status, support incidents, deletion completion, and tenant-isolation test outcomes.     |
| Governance           | Permission review completion, authorization revocation handling, access/export audit coverage, retention/deletion requests completed within organization policy.      |

Targets are an open planning task for the pilot. Metric definitions, denominators, cohort rules, data retention, and reporting permissions must be agreed before public or executive comparisons.

## 14. Roadmap, risks, dependencies, assumptions, and open decisions

### Release roadmap

| Release                | Scope boundary                                                                                                                                                                                                                                                                                                                                                                                                                            |
|------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| MVP / P0               | Organization and user onboarding; configurable hierarchy/RBAC; Android setup and compatibility messaging; authorized accessible recording sync plus manual import; core CRM and pipeline; cloud telephony ingestion path; transcription and evidence-linked summaries with confidence; follow-up tasks; basic analytics/notifications; audit, retention/deletion lifecycle; strict tenant isolation.                                      |
| Early post-launch / P1 | Configurable workflows; scorecards/coaching; advanced report filters/exports; expanded telephony integrations; HR integration discovery; stronger call matching and suggested actions; team comparisons.                                                                                                                                                                                                                                  |
| Later / P2             | In-app VoIP option; broad international localization and jurisdiction rollout; advanced AI automation; expanded ecosystem integrations; advanced analytics and configurable industry packages; staged customer communication hub (e.g., supported WhatsApp Business, email, and SMS workflows); broader business-operation modules only after separate discovery and approval; commercial packaging/billing only after pricing decisions. |

### Risks and mitigations

| Risk                                            | Response                                                                                                                                                             |
|-------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Android recording access varies                 | Some users cannot sync OEM recordings. Mitigate with compatibility messaging, explicit authorization, manual import, provider-side recording, and cohort visibility. |
| Call-recording legal/consent requirements vary  | Jurisdictions and contexts differ. Require qualified review and provider/customer responsibility mapping before rollout.                                             |
| AI error harms customer relationships           | False commitments or facts may be acted upon. Show evidence/confidence, route low-confidence items to review, retain provenance, and gate external actions.          |
| Poor audio and language variation               | Transcripts may be unreliable across environments and languages. Surface quality limits and avoid forcing structured facts from weak audio.                          |
| Telephony provider gaps/outages                 | Events may be delayed, duplicated, or unavailable. Use status visibility, recovery paths, provider-specific validation, and retain manual workflow options.          |
| Over-configurability increases setup burden     | Small teams may struggle with hierarchy, fields, and policy. Provide sensible defaults/templates while preserving optional configuration.                            |
| Sensitive data exposure                         | Audio/transcripts increase impact of access mistakes. Enforce tenant isolation, granular access, auditability, retention, and privacy review.                        |
| Metrics incentivize the wrong behavior          | Call volume or recording coverage may misrepresent quality. Pair activity metrics with outcomes and caveats; allow configurable coaching context.                    |
| Scope expansion delays launch                   | Universal scope can become unbounded. Hold P0 boundary and defer billing, VoIP, broad provider breadth, and advanced workflows.                                      |
| India-first localization/compliance assumptions | Operational or legal expectations can be misread. Validate with local users and qualified experts; do not encode legal conclusions in product defaults.              |

### Dependencies

- Android platform/device capability validation and a maintained compatibility matrix.

- Selection and validation of cloud telephony provider(s), event semantics, recording availability, and commercial access.

- Speech transcription and AI quality evaluation across target accents, languages, noise, and industry vocabulary; provider choice remains in TDD.

- Privacy/security review, terms/notices, recording consent model, retention/deletion rules, and jurisdiction-specific legal advice.

- Product design for configurable CRM fields/stages, hierarchy, custom roles, and approval policies with usable defaults.

- Operational support for integration health, processing failures, data export/deletion requests, and security incidents.

- Pilot organizations and representative devices for measured success baselines.

### Assumptions and recommendations

| Type           | Statement                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
|----------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Confirmed      | India-first; sales-driven businesses as the initial target; complete Business Operating Platform as the long-term product ambition; industry-independent/configurable architecture; CRM and call intelligence together in the initial release; AI autonomy configurable per organization; Android-first employee app; web-first management dashboard; no customer charging initially; custom plus predefined roles; configurable hierarchy; self-registration and invitations; strict tenant isolation; manual, invite, bulk CSV/Excel onboarding; future HR integration; SIM recording sync only where explicitly authorized and exposed; manual import fallback; cloud recording via provider APIs/webhooks where a provider path is validated; VoIP later. |
| Recommendation | Default AI behavior is assistive and review-first for external or consequential actions. Use explicit evidence and confidence cues. Provide small-business-ready defaults with optional configuration.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Assumption     | A first release can validate one cloud telephony integration path; provider selection and availability will be confirmed separately.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| Assumption     | The product can offer a useful SIM call metadata experience on some supported devices without promising universal completeness.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| Recommendation | Future billing flexibility should be allowed in product boundaries, but no payment, plan, entitlement, or monetization flow is required for launch.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |

### Open decisions for product/TDD planning

- Which initial cloud telephony provider(s) and provider recording modes are in launch scope?

- Which Android OS versions and device cohorts are supported, and how is compatibility reported?

- Which languages are in the initial transcription quality target, and what minimum quality is acceptable by use case?

- What retention defaults, deletion timing, backup handling, and hold behavior are offered, subject to legal review?

- Which authentication methods, organization verification, and account recovery policies are required?

- What are launch volume limits, SLOs, support hours, recovery objectives, and data residency expectations?

- Which CRM fields, pipeline defaults, scorecard templates, and analytics definitions ship as defaults?

- Which notification channels are in scope at launch?

- What pilot success thresholds and minimum sample sizes will determine release readiness?

- What jurisdiction-specific legal/compliance reviews and customer responsibilities are required before each market launch?

## 15. Requirements-to-user-stories traceability

| Requirement  | Pri. | Story  | Coverage                                                                                                                                                                                             |
|--------------|------|--------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FR-ADM-001   | P0   | US-001 | Create and manage tenant organizations with a clear lifecycle state and accountable owner.                                                                                                           |
| FR-ADM-002   | P0   | US-001 | Allow Super Admin platform operations without routine tenant content access; support audited exceptional access.                                                                                     |
| FR-ADM-003   | P0   | US-002 | Allow owners/admins to configure organization identity, locale, time zone, and workspace defaults.                                                                                                   |
| FR-ONB-001   | P0   | US-002 | Support both self-registration and invitation-based joining while requiring verified membership authorization.                                                                                       |
| FR-ONB-002   | P0   | US-003 | Allow admins to add employees manually, invite them, and import CSV/Excel with preview, validation, and error reporting.                                                                             |
| FR-ONB-003   | P1   | US-025 | Support future HR system integration without requiring it for launch.                                                                                                                                |
| FR-ORG-001   | P0   | US-004 | Allow an organization to configure hierarchy units and manager/reporting relationships.                                                                                                              |
| FR-RBAC-001  | P0   | US-005 | Provide predefined roles plus custom roles assembled from explicit permissions and scopes.                                                                                                           |
| FR-RBAC-002  | P0   | US-005 | Prevent privilege escalation and enforce least-privilege scope on records and actions.                                                                                                               |
| FR-RBAC-003  | P0   | US-005 | Allow permissions for sensitive actions, including export, audio, role changes, retention, and AI autonomy, to be separately controlled.                                                             |
| FR-MOB-001   | P0   | US-006 | Provide an Android-first employee setup flow that explains capabilities, limitations, and requested access before authorization.                                                                     |
| FR-MOB-002   | P0   | US-006 | Assess and communicate whether the device exposes recordings through supported mechanisms.                                                                                                           |
| FR-MOB-003   | P0   | US-006 | Let users explicitly authorize access to existing recordings where supported, and revoke that authorization.                                                                                         |
| FR-CALL-001  | P0   | US-007 | Capture permitted call metadata and SIM context when exposed and authorized, while marking unavailable fields as unavailable.                                                                        |
| FR-CALL-002  | P0   | US-006 | Never claim universal recording or independently record regular SIM calls.                                                                                                                           |
| FR-CALL-003  | P0   | US-008 | Offer manual file import when automatic synchronization is unavailable or not authorized.                                                                                                            |
| FR-CALL-004  | P0   | US-008 | Detect duplicate uploads and prevent duplicate processing while preserving a clear user-visible outcome.                                                                                             |
| FR-CALL-005  | P0   | US-009 | Associate recordings to calls only when matching evidence is sufficient; allow review or correction for uncertain matches.                                                                           |
| FR-CALL-006  | P0   | US-009 | Represent call and recording states from availability through processing, completion, failure, deletion, or retention expiry.                                                                        |
| FR-CTI-001   | P0   | US-010 | Define and support authorized cloud telephony ingestion through provider APIs/webhooks when a provider path is selected and validated; no specific vendor or universal provider coverage is implied. |
| FR-CTI-002   | P0   | US-010 | Identify provider event duplicates, outages, invalid payloads, and delayed deliveries with recoverable status.                                                                                       |
| FR-AI-001    | P0   | US-011 | Produce transcripts for eligible recordings with speaker/time cues when available and a visible processing state.                                                                                    |
| FR-AI-002    | P0   | US-012 | Provide call summaries and structured insights with links to supporting transcript/audio evidence where available.                                                                                   |
| FR-AI-003    | P0   | US-012 | Expose confidence or uncertainty and avoid presenting low-confidence extraction as verified fact.                                                                                                    |
| FR-AI-004    | P0   | US-011 | Allow authorized users to correct transcripts and CRM extraction; preserve correction provenance.                                                                                                    |
| FR-AI-005    | P0   | US-013 | Let organizations configure AI autonomy and approval requirements by action type.                                                                                                                    |
| FR-AI-006    | P0   | US-013 | Require configured approval before AI sends external messages or makes consequential CRM changes; support review, edit, approve, reject, and audit.                                                  |
| FR-AI-007    | P1   | US-012 | Suggest next-best actions, objections, intent, commitments, risks, and coaching opportunities with evidence and confidence.                                                                          |
| FR-CRM-001   | P0   | US-014 | Create, view, update, search, and archive contacts and leads with configurable fields.                                                                                                               |
| FR-CRM-002   | P0   | US-014 | Support configurable lead stages/pipelines, ownership, reassignment, and stage history.                                                                                                              |
| FR-CRM-003   | P0   | US-015 | Show a customer timeline combining authorized calls, notes, tasks, and stage changes.                                                                                                                |
| FR-CRM-004   | P0   | US-015 | Create tasks and follow-ups manually and from approved AI suggestions.                                                                                                                               |
| FR-CRM-005   | P0   | US-014 | Detect likely duplicate contacts/leads and provide a review/merge path with history preserved.                                                                                                       |
| FR-COACH-001 | P1   | US-016 | Allow managers to define scorecards and evaluate calls with evidence-supported criteria.                                                                                                             |
| FR-COACH-002 | P1   | US-016 | Provide employees access to appropriate feedback and a way to acknowledge or respond.                                                                                                                |
| FR-AN-001    | P0   | US-017 | Provide role-scoped dashboards for pipeline, activity, follow-ups, call processing, and outcomes.                                                                                                    |
| FR-AN-002    | P1   | US-017 | Allow authorized analysts to filter, compare, and export scoped reports with period and metric definitions.                                                                                          |
| FR-AN-003    | P0   | US-017 | Distinguish missing, unavailable, estimated, and measured data; show freshness and scope.                                                                                                            |
| FR-WF-001    | P1   | US-018 | Allow admins to configure workflows using business events, conditions, actions, and optional approval steps.                                                                                         |
| FR-WF-002    | P1   | US-018 | Show workflow execution status and actionable failure reasons; avoid silent repeated side effects.                                                                                                   |
| FR-NOT-001   | P0   | US-019 | Notify users of assigned work, approvals, processing outcomes, and policy-relevant status using configurable channels/preferences.                                                                   |
| FR-INT-001   | P0   | US-010 | Let admins configure scoped cloud telephony connections and view connection health for the validated provider path selected for a pilot.                                                             |
| FR-OPS-001   | P0   | US-026 | Track tenant-scoped recording duration/size, processing status, retries, and AI operations for operations and pilot measurement.                                                                     |
| FR-OPS-002   | P0   | US-026 | Apply configurable upload/processing safeguards and explain delay or rejection to affected users.                                                                                                    |
| FR-OPS-003   | P1   | US-026 | Provide permissioned tenant-level usage and estimated service-cost reporting without implying billing.                                                                                               |
| FR-OPS-004   | P1   | US-026 | Alert authorized operators to unusual usage, repeated failures, capacity pressure, or provider backlog.                                                                                              |
| FR-INT-002   | P1   | US-025 | Provide documented data import/export and integration controls for approved external systems.                                                                                                        |
| FR-GOV-001   | P0   | US-020 | Record material authentication, authorization, data access, export, policy, AI action, and administrative events in an audit trail.                                                                  |
| FR-GOV-002   | P0   | US-020 | Support organization-configured retention rules and user/admin deletion requests with visible status and completion evidence.                                                                        |
| FR-GOV-003   | P0   | US-021 | Apply tenant isolation to records, media, search, analytics, exports, and background/system actions.                                                                                                 |
| FR-GOV-004   | P0   | US-006 | Honor revocation of recording access and prevent new sync until authorization is restored.                                                                                                           |
| FR-GOV-005   | P0   | US-020 | Support data minimization, access review, and privacy notices appropriate to the organization and jurisdiction.                                                                                      |

### Traceability notes

Each FR maps to at least one story; story acceptance criteria cover the primary observable outcome. Some stories span multiple requirements by design. NFRs, business rules, privacy controls, and journey-level requirements are cross-cutting and are additionally represented in Sections 08–13. Release planning should preserve these links when requirements change.

## Appendix A. Edge-case response summary

| Edge case                       | Required outcome                                                                                                   |
|---------------------------------|--------------------------------------------------------------------------------------------------------------------|
| Unsupported Android device      | Mark sync unsupported; explain why at a product level; offer manual import and cloud telephony alternatives.       |
| No accessible recording         | Retain permitted call metadata; show recording unavailable; allow CRM association/manual import.                   |
| Permission revoked              | Stop new sync immediately; preserve prior data per retention policy; explain restore option.                       |
| Duplicate upload/provider event | Do not duplicate processing or side effects; link to existing item and record the deduplication outcome.           |
| Call/recording mismatch         | Mark uncertain; request review; do not silently attach or infer customer identity.                                 |
| Failed processing               | Show stage, reason, retry eligibility, and manual next step; do not show success.                                  |
| Poor audio / low confidence     | Flag limitations; withhold unverified structured CRM writes; request review/correction.                            |
| Deletion/retention conflict     | Show lifecycle status; honor applicable hold/policy; keep auditable evidence without unnecessary content exposure. |
| Cross-tenant access attempt     | Deny without revealing target content or existence; audit relevant attempts.                                       |
| Integration outage              | Show health and lag; pause safely; recover delayed events idempotently; notify relevant admins.                    |
| CSV invalid rows                | Preview row-level errors; allow valid rows to proceed only after confirmation; preserve an error report.           |
| AI action awaiting approval     | Keep action pending and visible; expire or cancel per policy; never imply it has been completed.                   |
| Analytics data gap              | Label unavailable/incomplete data; do not substitute zero or imply performance failure.                            |

## Appendix B. Glossary

| Term                    | Definition                                                                                                                             |
|-------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| Tenant                  | An organization’s isolated DialNest workspace and data boundary.                                                                       |
| SIM call                | A call placed through the device’s regular cellular dialer, outside DialNest-controlled VoIP.                                          |
| Accessible recording    | An existing recording that the user explicitly authorizes DialNest to access and that the device exposes through supported mechanisms. |
| Cloud telephony         | Calls handled by an external telephony/PBX provider that may expose recording events or files through authorized integration.          |
| AI autonomy             | Organization-configured permission for AI to analyze, draft, recommend, update, or take actions, with approval gates.                  |
| Evidence-linked insight | An AI-generated claim connected to transcript/audio evidence and accompanied by confidence or uncertainty cues.                        |
| TDD                     | Technical Design Document. Defines how the product requirements will be implemented.                                                   |
| P0/P1/P2                | Priority levels defined in Section 05: launch-critical, high-value staged, and later optional/advanced.                                |

## Document control

| Version | Date            | Change                                                                                                                                       |
|---------|-----------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0     | 8 December 2026 | Initial product requirements baseline based on confirmed DialNest decisions and clearly marked recommendations, assumptions, and open items. |

## 16. Universal CRM domain model and configurable industry workflows

This section makes explicit the shared CRM vocabulary synthesized from RASIKA and SalesLoop. It defines product concepts, not a physical database design. An organization may rename labels and configure fields, stages, layouts, requiredness, and workflows without changing the shared meaning of records.

| Domain concept                   | Product meaning                                                                                                               | MVP boundary                                                                 |
|----------------------------------|-------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|
| Organization / tenant            | Isolated business workspace with members, policy, configuration, and hierarchy.                                               | P0                                                                           |
| User, role, team, hierarchy unit | A person and scoped authority within the organization’s configurable operating structure.                                     | P0                                                                           |
| Lead                             | A person or business showing potential interest that has not necessarily qualified as an active opportunity.                  | P0                                                                           |
| Contact                          | A known person with communication details and relationship history.                                                           | P0                                                                           |
| Account / company                | An organization related to one or more contacts, leads, or opportunities.                                                     | Basic grouping P0; advanced relationship modeling P1                         |
| Opportunity / deal               | A qualified potential commercial outcome associated with customer records, owner, stage, amount/date when known, and history. | Core pipeline support P0; advanced forecasting P1/P2                         |
| Activity                         | A call event, note, meeting, message event, or other dated interaction with provenance and access scope.                      | Calls, notes, tasks P0; additional channels later                            |
| Recording asset                  | Audio available through an authorized source, independent of whether it can be matched to a call or customer.                 | P0                                                                           |
| Task / follow-up                 | Work with owner, status, due date when set, source, and related customer/opportunity.                                         | P0                                                                           |
| Pipeline / stage                 | Organization-configured progression and auditable stage history.                                                              | At least one configurable pipeline P0; multiple and conditional pipelines P1 |
| Territory / segment              | Optional assignment dimensions such as geography, market, product, or business unit.                                          | Extensible fields/dimensions P0; dedicated territory planning P1             |

### Configuration rules

- Provide a usable general-purpose default data model and pipeline. Admins can configure organization-specific fields, labels, stages, and required fields without creating a product fork.
- Common views and search must make configured fields discoverable. Required-field changes must not silently invalidate existing records; admins receive impact information and a migration/review path.
- Industry packs, terminology presets, and workflow templates are optional starting points, not assumptions about customer process. They are P1/P2 until validated.
- Territory, branch, region, product line, service line, and customer segment can be represented as configurable dimensions. P0 does not promise a full territory planning or quota management suite.
- Deduplication is advisory. Merge requires an authorized user, preserves history and provenance, and can be audited.
- Lead, contact, account, and opportunity are distinct concepts even where an organization elects to use fewer of them.

## 17. Source contribution and decision log

Source labels: **Adopted** means retained in the consolidated product requirements; **Modified** means retained with scope or priority adjusted; **Deferred** means intentionally moved beyond MVP; **Excluded** means inconsistent with confirmed direction, unsupported, or a technology-design detail. Source documents are read-only and remain unchanged.

| Source                                                                                                     | Adopted                                                                                                                                                                                                                      | Modified / deferred                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Excluded and rationale                                                                                                                                                                                                               |
|------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Uploaded consolidated requirements baseline (MatriX_PRD_Consolidated_v1.1.md; product identity superseded) | Requirements discipline; confirmed product direction; tenant isolation; explicit assumptions/open decisions; role scopes; evidence-linked AI; privacy lifecycle; stable IDs and traceability.                                | Reconciled MVP cloud telephony language to a validated, cohort-dependent integration path; separated core AI summaries from advanced coaching and automation; clarified P0/P1 CRM breadth.                                                                                                                                                                                                                                                                          | Any interpretation that converts recommendations or assumptions into confirmed product commitments.                                                                                                                                  |
| SalesLoop PRD v1.0                                                                                         | End-to-end lead-to-call-to-insight-to-follow-up workflow; customer timeline; manual recording import; duplicate handling; operational usage and cost visibility; actionable processing failures; CSV onboarding.             | Cost controls are product operations (usage visibility, configurable safeguards and alerts), not customer billing. Initial supported ingestion and AI workload limits must be validated in the pilot/TDD.                                                                                                                                                                                                                                                           | Razorpay, subscriptions, plan enforcement, specific AI/vendor/model/API/framework choices, and any fixed customer segment or vertical. They conflict with deferred monetization, user constraints, or technology-agnostic PRD scope. |
| RASIKA PRD v0.1                                                                                            | CRM breadth across leads, contacts, companies, opportunities, activities, tasks, territories and configurable workflows; manager and support personas; evidence-based AI; compatible-source recording lifecycle and privacy. | Industry-independent architecture means configurable common primitives, not every industry-specific feature or vertical workflow in P0. Dedicated territory management, communication channels, broad automation, industry packs, and advanced CRM features are P1/P2. Auto-discovery is limited to explicitly authorized and supported mechanisms; manual import remains a fallback. AI summary/transcript stays in MVP while richer scoring/extraction is staged. | Broad or automatic recording claims, silent identity matching, and statements that imply a device can always expose files.                                                                                                           |
| CallSync PRD Final v1.0                                                                                    | Detailed device compatibility, onboarding, supported recording source discovery, explicit access, upload/retry/status, duplicate and uncertain matching, retention/deletion, privacy and processing lifecycle.               | Android sync is conditional on explicit authorization and supported exposure; call metadata is captured only when available and authorized. CRM and call intelligence ship together under the confirmed DialNest direction; CallSync’s CRM/AI-later sequence is not adopted.                                                                                                                                                                                        | CallSync brand/product references, direct recording or permission bypass, proposed architecture/entities/APIs/stack, and subscription artifacts.                                                                                     |

### Material conflict resolutions

| Conflict                                                       | Resolution in this PRD                                                                                                                                                                                                        | Status                                             |
|----------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| Automatic or universal Android recording vs device limitations | No guaranteed universal SIM recording. Sync only recordings the user explicitly authorizes and supported device mechanisms expose; manual import is fallback.                                                                 | Confirmed constraint                               |
| Recording metadata available everywhere vs restricted access   | Record only permitted and exposed metadata; unavailable fields remain explicitly unavailable.                                                                                                                                 | Confirmed constraint                               |
| CRM and AI delayed until later vs together at launch           | Core CRM plus eligible recording transcription and evidence-linked summary are both P0. Advanced coaching, forecasting, broad automation, and rich AI extraction are staged.                                                  | Confirmed direction; details prioritized here      |
| Every industry fully supported from day one vs feasible MVP    | Industry-independent CRM foundation from day one through configurable fields, labels, and pipelines; sales-driven businesses are the initial target, while industry-specific packages and dedicated workflow depth are later. | Confirmed direction; staged interpretation         |
| Cloud telephony P0 vs no provider chosen                       | Provider APIs/webhooks are the allowed ingestion route. A validated path is pilot-dependent; provider breadth and vendor choice remain open.                                                                                  | Open dependency                                    |
| SalesLoop billing and cost controls vs no charging             | No pricing, subscriptions, billing, payment, or entitlements in launch. Internal usage metering, operational cost visibility, safeguards, and alerts may be used to operate safely.                                           | Monetization deferred; safeguard details open      |
| RASIKA P0 workflow automation vs DialNest P1                   | Tasks and follow-up actions are P0; configurable multi-step workflow builder is P1.                                                                                                                                           | Resolved                                           |
| Configurable AI autonomy vs safety                             | Organization-level action policies are required. Defaults are assistive; externally visible or consequential actions require configured approval until an organization explicitly authorizes otherwise, with audit.           | Confirmed direction plus documented recommendation |

## 18. Operational usage and cost safeguards

These are service-operability requirements and do not constitute customer monetization. They avoid unbounded storage or processing while the product is free during initial development.

| ID         | Pri. | Requirement                                                                                                                                                                                                                            |
|------------|------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FR-OPS-001 | P0   | Track recording duration/size, processing state, retries, and AI operations by tenant for operational support and pilot measurement; access is permissioned.                                                                           |
| FR-OPS-002 | P0   | Provide administrators/operators with configurable abuse and capacity safeguards for upload and processing, plus a visible explanation when a safeguard delays or rejects work. Exact limits are set through pilot validation and TDD. |
| FR-OPS-003 | P1   | Provide tenant-level usage and estimated service-cost reporting to authorized operators, with clear definitions and no customer billing implication.                                                                                   |
| FR-OPS-004 | P1   | Alert authorized operators on unusual usage, repeated failures, storage/processing pressure, or provider backlog. Thresholds are deployment/pilot configuration, not product-owner confirmed numbers.                                  |

## 19. Measurable quality targets and pilot exit criteria

Numerical thresholds below are **proposed pilot targets for ratification**, not confirmed commitments. They turn qualitative NFRs into measurable exit checks without pretending the source PRDs established service capacity. Product and engineering must baseline and approve them before pilot entry; any change is recorded in the next change log.

| Measure               | Proposed pilot target                                                                                                                                                  | Measurement boundary                                                                          |
|-----------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------|
| Core web interaction  | 95th percentile at or below 3 seconds for agreed common read actions at the pilot’s declared load.                                                                     | Excludes external provider/AI processing; representative tenant and dataset must be declared. |
| Mobile interaction    | 95th percentile at or below 3 seconds for agreed local/navigation actions; background synchronization does not block core CRM use.                                     | Supported Android cohort, network conditions recorded.                                        |
| Upload reliability    | At least 99% of eligible uploads reach a terminal success/failure state; interrupted uploads are resumable or actionable.                                              | Denominator: eligible attempts; exclude user-cancelled attempts and disclose exclusions.      |
| Processing visibility | 100% of accepted recordings show a processing state and eventual success, actionable failure, or policy-based cancellation.                                            | No silent disappearance; processing completion time reported by source and file cohort.       |
| Tenant access control | 100% pass rate on the agreed cross-tenant access verification suite before pilot and after material access-control changes.                                            | Includes records, media, search, analytics, exports, and background actions.                  |
| Audit coverage        | 100% of defined sensitive actions produce an attributable audit event or a visible failure to complete.                                                                | Sensitive action catalogue is approved before pilot.                                          |
| Deletion lifecycle    | 100% of sampled eligible deletion requests reach a visible terminal state within the organization’s configured policy window.                                          | Source audio and derived artifacts included; holds clearly excluded and reported.             |
| AI evidence           | 100% of generated factual summary claims provide a transcript evidence reference when transcript evidence exists; unsupported claims are marked uncertain or withheld. | Human-reviewed pilot sample; sample size and rubric agreed before testing.                    |
| AI correction         | Corrections to transcripts/structured suggestions retain actor, timestamp, prior value, and provenance in 100% of sampled cases.                                       | Authorized correction path only.                                                              |
| Adoption and outcomes | Baselines are captured for activation, lead ownership/next step, follow-up completion, and accessible recording rates by device/provider cohort.                       | No causal business claim from descriptive pilot data alone.                                   |

### Pilot exit criteria

A pilot cohort is ready to exit when all of the following are true:

1.  Core journeys in Section 08 work end-to-end for the defined cohort: tenant/user setup; CRM record and pipeline work; call/recording intake through at least one applicable authorized source; evidence-linked intelligence; and owned follow-up.
2.  The supported Android/device matrix and recording-source behavior are documented. Unsupported scenarios correctly fall back to manual import or no-recording call workflows, without implying recording availability.
3.  Cross-tenant and role-scope checks pass; sensitive access, export, AI action, retention and deletion events are auditable.
4.  Uploads and processing provide terminal, actionable outcomes and satisfy the ratified pilot reliability targets.
5.  Privacy notices, organizational recording policy, consent/responsibility allocation, retention/deletion behavior, and legal review are approved for the cohort’s jurisdictions and use cases.
6.  AI output quality is reviewed against an agreed human rubric; low-confidence behavior and corrections work; no unapproved external action is executed.
7.  The pilot has a baseline report for activation, CRM usage, follow-up, call/recording coverage by source, processing reliability, AI corrections, and operational usage/cost.
8.  Product, operations, security/privacy, and pilot owners record unresolved defects and make an explicit proceed/hold decision against the approved thresholds.

## 20. Approved implementation direction and technical constraints for the SRS

This section records implementation decisions agreed during architecture discovery. It is a handoff to the SRS/TDD, not a replacement for product requirements. Where a provider or deployment capability is incompatible with the zero-spend constraint, the conflict is explicitly marked unresolved rather than silently treated as solved.

### 20.1 Confirmed technology and architecture decisions

| Area                         | Decision                                                              | Status / qualification                                                                                 |
|------------------------------|-----------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|
| Architecture style           | Modular monolith                                                      | Confirmed                                                                                              |
| Web management application   | Next.js                                                               | Confirmed                                                                                              |
| Android employee application | Android-first; Kotlin/native implementation is the proposed direction | Kotlin implementation choice still requires final confirmation                                         |
| Backend                      | Python + FastAPI                                                      | Confirmed                                                                                              |
| Primary database             | PostgreSQL hosted by Supabase                                         | Confirmed                                                                                              |
| Audio/file storage           | Private Supabase Storage                                              | Confirmed                                                                                              |
| Authentication               | Supabase Auth                                                         | Confirmed                                                                                              |
| Background job framework     | Celery                                                                | Confirmed                                                                                              |
| Queue/message broker         | Redis                                                                 | Confirmed                                                                                              |
| AI provider                  | Google Gemini                                                         | Confirmed provider; exact model and transcription path remain open                                     |
| Real-time delivery           | Server-Sent Events (SSE)                                              | Confirmed                                                                                              |
| Email provider               | Brevo                                                                 | Confirmed preference                                                                                   |
| Push notifications           | Brevo requested                                                       | Compatibility with mobile/web push under free plan is unresolved; do not claim support until validated |
| API deployment               | Render is the proposed host                                           | Free-tier behavior and operational limits must be validated                                            |
| Web deployment               | Vercel is the proposed host                                           | Free-tier usage and project eligibility must be validated                                              |
| Worker deployment            | Separate deployment from API                                          | Confirmed; free host/provider remains unresolved                                                       |
| Cost policy                  | Strictly ₹0 from development through initial deployment               | Confirmed hard constraint; no paid plans, paid upgrades, or automatic billing                          |

### 20.2 Zero-spend constraint

The initial development, test, and deployment plan must operate without spending money. A free tier is not an availability or production-SLA guarantee. The implementation must:

- Never automatically upgrade a provider plan or incur paid usage.
- Make quotas, rate limits, storage limits, sleep/cold-start behavior, and service restrictions visible to operators.
- Fail safely when a free quota is exhausted; preserve queued work and user data where possible.
- Provide export and migration paths so a provider’s free-tier restriction does not make the product or data inaccessible.
- Avoid designing P0 around a service that has no viable free deployment mode.
- Record any capability that cannot be delivered within ₹0 as a blocked/open decision, not as a hidden assumption.

### 20.3 Provider compatibility and unresolved conflicts

Brevo remains the selected email provider. The request to use Brevo for Android/web push is recorded, but Brevo’s free-plan feature set must be validated against the required push channels. If it cannot provide the required push channel at ₹0, the push-provider decision remains open for owner approval. Firebase Cloud Messaging is a recommended no-cost candidate, not an approved replacement.

Render is the proposed API host, but the worker must be separately deployed. If Render does not offer a free dedicated worker, the worker host must be selected from a genuinely free alternative or the deployment plan must be revised with explicit owner approval. The SRS must not describe a paid Render worker as part of the zero-cost baseline.

### 20.4 Architecture design rules to be specified in the SRS

The SRS shall define:

- One backend repository/codebase with distinct API and worker process entry points.
- Business modules with explicit responsibilities and public interfaces.
- REST APIs for web and Android clients.
- PostgreSQL as the durable source of truth; Redis as a broker/cache, not the system of record.
- Durable job intent and recovery through a PostgreSQL-backed job/outbox record.
- Idempotent Celery tasks, bounded retries, and visible terminal failure states.
- Supabase Auth token verification in FastAPI, with DialNest-owned organization membership and authorization.
- Tenant isolation at API and database layers; RLS strategy must be explicit and tested.
- SSE for server-to-client event delivery; durable notification/event state remains in PostgreSQL.
- Gemini behind a provider adapter with versioned prompts, structured outputs, evidence references, evaluation, and rate-limit handling.
- Private audio storage and signed, short-lived access paths; no audio bytes in Redis messages.
- Brevo email integration separated from push notification delivery.
- A modular monolith that can later extract heavy workloads without requiring a rewrite of the domain model.

### 20.5 Product and architecture items that remain open

Initial pilot segment and organization size; exact Android OS/OEM/device compatibility matrix and distribution channel; Kotlin approval; cloud telephony provider (only if pilot requires it); initial transcription languages and Gemini model; push provider; action-by-action AI autonomy matrix; call participant notice/consent and organizational responsibilities; retention/deletion/backup/legal-hold matrix; free worker host and Redis free-tier provider; pilot volumes, SLOs, and recovery objectives.

## 21. Product-owner decision register for MVP readiness

The following decisions must be resolved before the PRD can be treated as a fully baselined implementation contract. Recommendations are not approvals.

| Decision                                    | Current status                                         | Why it matters                                                                                                                                                                                                                      | Required resolution                                                                                                               |
|---------------------------------------------|--------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| Initial pilot segment                       | Open                                                   | Sales workflows, terminology, fields, integrations, and success metrics differ by segment.                                                                                                                                          | Select one primary pilot segment and one secondary validation segment, if any.                                                    |
| Target organization size                    | Open                                                   | Affects onboarding, hierarchy depth, administration, support, and performance assumptions.                                                                                                                                          | Define the first supported customer profile and representative team size.                                                         |
| AI autonomy level                           | Configurable by organization; exact launch policy open | Determines which actions AI may execute and which require human approval.                                                                                                                                                           | Approve an action-by-action launch policy; default to review-first for external and consequential actions.                        |
| Cloud telephony provider                    | Open; pilot-gated                                      | Cloud telephony is not a general P0 dependency. It becomes a pilot-specific P0 dependency only if the selected cohort requires it and the provider, event model, recording access, and commercial/technical approval are validated. | Select and test at least one provider before any pilot that depends on cloud telephony, or explicitly exclude it from that pilot. |
| Android compatibility and distribution      | Open                                                   | Call metadata and recording access may be restricted by Android versions, OEMs, permissions, distribution policies, and device behavior.                                                                                            | Define supported OS/device cohorts, distribution channel, permission feasibility, and fallback behavior.                          |
| Call participant notice/consent model       | Open; legal review required                            | Employee authorization to import an existing file does not establish the legal basis or notice for recording the conversation.                                                                                                      | Define organization/provider responsibilities and approved workflows with qualified legal review.                                 |
| Initial transcription languages             | Open                                                   | Accuracy, diarization, evaluation, and AI usefulness depend on language and accent coverage.                                                                                                                                        | Select launch languages and minimum quality thresholds using representative pilot audio.                                          |
| Customer communication channels             | Staged; not P0                                         | WhatsApp Business, email, and SMS require separate providers, permissions, templates, delivery semantics, and policy decisions.                                                                                                     | Prioritize channels and define whether DialNest sends, receives, or only records activity in each channel.                        |
| Broader business operating modules          | Long-term ambition; scope open                         | “Business Operating Platform” can become unbounded without named workflows and release criteria.                                                                                                                                    | Add modules only through separate discovery, measurable user outcomes, and explicit release approval.                             |
| Retention, deletion, backup and legal holds | Open                                                   | Audio and derived AI data may persist in replicas, backups, exports, and downstream systems.                                                                                                                                        | Approve a lifecycle matrix covering source audio, transcript, summaries, embeddings, exports, logs, backups, and holds.           |
| Pilot volume and service objectives         | Proposed targets only                                  | Capacity, storage, AI cost, support, and reliability cannot be sized without workload assumptions.                                                                                                                                  | Approve representative volume, concurrency, retention, SLOs, recovery objectives, and cost safeguards.                            |

## 22. Change log

| Version | Date            | Change                                                                                                                                                                                                                                                                                                                                                                  |
|---------|-----------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0     | 8 December 2026 | Initial consolidated DialNest product baseline.                                                                                                                                                                                                                                                                                                                         |
| 1.1     | 8 December 2026 | Added universal CRM domain model, source contribution and decision log, operational usage/cost controls, ratifiable pilot quality targets, and pilot exit criteria.                                                                                                                                                                                                     |
| 1.2     | 8 December 2026 | Consolidated the uploaded revised requirements baseline with DialNest decisions; clarified sales-first go-to-market vs industry-independent architecture and long-term Business Operating Platform ambition; corrected cloud-telephony priority; added approved technology direction, strict zero-spend constraints, and provider/deployment conflicts for SRS handoff. |

### Consolidation note

This v1.2 document supersedes the earlier DialNest PRD v1.1 and incorporates the substantive requirements from the user-uploaded revised consolidated PRD v1.1. The uploaded file’s legacy product identity is not retained. Where source requirements conflicted with later explicit DialNest decisions, the latest DialNest decisions govern; unresolved technical or legal questions remain visibly open.
