# DialNest Requirements Traceability Matrix (RTM)

**Status Vocabulary (SRS §21):** `Not Started` | `Designed` | `In Progress` | `Implemented` | `Verified` | `Deferred` | `Blocked` | `Rejected`  
*Note: `Verified` requires executed automated test evidence after final edits.*

---

## P0 Functional, Security, AI, Recording & Operations Requirements

| Requirement ID | Requirement summary | Priority | Module | Design/ADR | Test(s) | Status | Evidence / blocker |
|---|---|---|---|---|---|---|---|
| `FR-ADM-001` | Create & manage tenant organizations with lifecycle state and owner | P0 | `organizations` | `ADR-001`, `ADR-002` | `test_phase2_isolation_and_rbac.py` | Verified | Org creation & lifecycle endpoints verified |
| `FR-ADM-002` | Super Admin ops without routine tenant content access; audited support grants | P0 | `governance`, `rbac` | `ADR-002`, `THREAT_MODEL` | `test_platform_super_admin_isolation_and_audited_support_grant` | Verified | Grant creation, scope check, audit, & revoke verified |
| `FR-ADM-003` | Configure org identity, locale, timezone, working hours, workspace defaults | P0 | `organizations` | `ADR-001`, `ADR-002` | `test_phase2_isolation_and_rbac.py` | Verified | `GET/PATCH /organizations/current` verified |
| `FR-ONB-001` | Self-registration & invitation-based joining with verified membership | P0 | `identity`, `organizations` | `ADR-003` | `test_invitation_acceptance_suspension_and_session_invalidation` | Verified | Self-reg & email-bound invite accept/revoke verified |
| `FR-ONB-002` | Manual, invite, and CSV/Excel employee import with row preview & validation | P0 | `organizations` | `IMPLEMENTATION_PLAN` | `test_employee_csv_onboarding_preview_and_commit` | Verified | Row-level preview & valid-only commit verified |
| `FR-ORG-001` | Configurable org hierarchy units and manager reporting lines | P0 | `organizations`, `rbac` | `ADR-002` | `test_cross_tenant_isolation_and_hierarchy_boundaries` | Verified | Teams tree, cycle guard, & cross-tenant block verified |
| `FR-RBAC-001` | Predefined roles + custom roles from explicit permissions and scopes | P0 | `rbac` | `ADR-001` | `test_rbac_unit.py`, `test_custom_role_escalation_blocked_end_to_end` | Verified | System + custom roles verified |
| `FR-RBAC-002` | Prevent privilege escalation and enforce least-privilege record/action scope | P0 | `rbac`, `tenancy` | `THREAT_MODEL` | `test_custom_role_escalation_blocked_end_to_end` | Verified | Creator ceiling & scope checks verified |
| `FR-RBAC-003` | Separate sensitive permissions (export, audio, role changes, retention, AI autonomy) | P0 | `rbac` | `THREAT_MODEL` | `test_rbac_unit.py` | Verified | Sensitive permission catalogue verified |
| `FR-MOB-001..003` | Android setup flow, recording exposure check, explicit auth & revocation | P0 | `recordings` (API) / `apps/android` (UI) | `ADR-004` | Backend API Phase 5; Android deferred | Designed | Android UI deferred per `ADR-004` |
| `FR-CALL-001` | Capture permitted call metadata & SIM context; mark unavailable fields explicitly | P0 | `recordings`, `crm` | `IMPLEMENTATION_PLAN` | `test_ai_pipeline_evidence_human_correction_survival_and_approval_queue` | Verified | Call logging + `unavailable_fields` verified |
| `FR-CALL-002` | Never claim universal recording or independently record SIM calls | P0 | `recordings` | `ADR-004` | `test_recording_upload_dedup_revocation_and_cross_tenant_isolation` | Verified | Device-auth gated + manual fallback verified |
| `FR-CALL-003` | Manual audio file import/upload fallback | P0 | `recordings` | `ADR-003` | `test_recording_upload_dedup_revocation_and_cross_tenant_isolation` | Verified | Pre-signed manual upload & finalize verified |
| `FR-CALL-004` | Detect duplicate uploads and prevent duplicate processing idempotently | P0 | `recordings` | `ADR-003` | `test_recording_upload_dedup_revocation_and_cross_tenant_isolation` | Verified | Idempotency-Key & SHA-256 deduplication verified |
| `FR-CALL-005` | Associate recordings to calls only with sufficient evidence; review queue for uncertain | P0 | `recordings` | `IMPLEMENTATION_PLAN` | `recordings.py` (`resolve_recording_match`) | Verified | `uncertain_review` default + explicit match resolution |
| `FR-CALL-006` | Full recording lifecycle state machine (upload → processing → review → retention/delete) | P0 | `recordings` | `ADR-003` | `test_phase5_recordings_and_ai.py` | Verified | Transition guards & separate upload/AI/review states |
| `FR-CTI-002` | Idempotent provider event/webhook handling with outage/duplicate recovery | P0 | `recordings` | `ADR-003` | `test_worker_retry_dead_letter_lease_recovery_and_webhook_idempotency` | Verified | Replay deduplication verified |
| `FR-AI-001` | Transcripts with speaker/time cues and visible processing state | P0 | `ai_intelligence` | `ADR-003` | `test_ai_pipeline_evidence_human_correction_survival_and_approval_queue` | Verified | Segments, speakers, timestamps & states verified |
| `FR-AI-002` | Call summaries & structured insights linked to transcript/audio evidence | P0 | `ai_intelligence` | `ADR-003` | `test_ai_pipeline_evidence_human_correction_survival_and_approval_queue` | Verified | Evidence segment IDs linked and verified |
| `FR-AI-003` | Expose confidence/uncertainty; block low-confidence claims as verified fact | P0 | `ai_intelligence` | `ADR-003` | `test_ai_pipeline_evidence_human_correction_survival_and_approval_queue` | Verified | `unknown` / `insufficient_evidence` + `needs_review` |
| `FR-AI-004` | Authorized user correction of transcripts & extractions with provenance; survive reruns | P0 | `ai_intelligence` | `ADR-003` | `test_ai_pipeline_evidence_human_correction_survival_and_approval_queue` | Verified | Corrections & `ReviewDecision` survive AI reruns |
| `FR-AI-005` | Org-configurable AI autonomy and approval policy by action type | P0 | `ai_intelligence` | `ADR-003` | `ai.py` (`put_autonomy_policy`) | Verified | Policy matrix defaults & updates verified |
| `FR-AI-006` | Approval queue before external messages or consequential CRM writes | P0 | `ai_intelligence`, `crm` | `ADR-003` | `test_ai_pipeline_evidence_human_correction_survival_and_approval_queue` | Verified | Pending approval + task creation (`due_at=None`) |
| `FR-CRM-001` | Create, view, update, search, archive contacts & leads with configurable fields | P0 | `crm` | `ADR-002` | `test_phase3_crm_and_onboarding.py`, `test_phase8_backend_completeness.py` | Verified | Full CRUD, sort, CSV import/export, convert & scope verified |
| `FR-CRM-002` | Configurable pipelines/stages, ownership, reassignment, stage history | P0 | `crm` | `ADR-002` | `test_phase3_crm_and_onboarding.py` | Verified | Pipelines, transitions & stage history verified |
| `FR-CRM-003` | Chronological customer timeline (calls, notes, tasks, stage changes) | P0 | `crm` | `IMPLEMENTATION_PLAN` | `test_crm_lifecycle_duplicate_merge_concurrency_and_timeline` | Verified | Unified timeline endpoint verified |
| `FR-CRM-004` | Tasks & follow-ups created manually or from approved AI suggestions | P0 | `crm`, `ai_intelligence` | `IMPLEMENTATION_PLAN` | `test_phase3_crm_and_onboarding.py`, `test_phase5_recordings_and_ai.py` | Verified | Manual & AI-approved task paths both verified |
| `FR-CRM-005` | Detect duplicate contacts/leads and provide review/merge preserving history | P0 | `crm` | `IMPLEMENTATION_PLAN` | `test_crm_lifecycle_duplicate_merge_concurrency_and_timeline` | Verified | India phone norm, 409 candidate & merge verified |
| `FR-CRM-006` | Manage accounts/companies linked to contacts, leads, and deals | P0 | `crm` | `ADR-002` | `test_phase3_crm_and_onboarding.py` | Verified | Accounts CRUD & scoped links verified |
| `FR-CRM-007` | Manage opportunities/deals with owner, stage, history, minor-unit amount, close date | P0 | `crm` | `ADR-002` | `test_phase3_crm_and_onboarding.py` | Verified | Deals, minor-unit INR, optimistic concurrency verified |
| `FR-CRM-008` | Customer notes and activities with actor, timestamp, and source | P0 | `crm` | `ADR-002` | `test_phase3_crm_and_onboarding.py` | Verified | Activities & timeline entries verified |
| `FR-AN-001` | Role-scoped analytics for pipeline, activity, follow-ups, call processing, outcomes | P0 | `analytics` | `IMPLEMENTATION_PLAN` | `test_analytics_scope_unavailable_vs_zero_and_audited_export` | Verified | Scoped summary & audited CSV export verified |
| `FR-AN-003` | Distinguish missing/unavailable vs zero; expose freshness & scope | P0 | `analytics` | `IMPLEMENTATION_PLAN` | `test_analytics_scope_unavailable_vs_zero_and_audited_export` | Verified | `unavailable` vs `measured` + definitions verified |
| `FR-NOT-001` | Notifications for assignments, approvals, processing outcomes, policy events | P0 | `notifications` | `ADR-003` | `test_notifications_idempotency_preferences_failure_and_sse_isolation` | Verified | Idempotency, failure tracking, prefs & SSE isolation verified |
| `FR-GOV-001` | Immutable audit trail for auth, RBAC, access, export, AI, and admin events | P0 | `governance` | `THREAT_MODEL` | `test_phase2_isolation_and_rbac.py` | Verified | Audit persistence & tenant-scoped query verified |
| `FR-GOV-002` | Org retention rules and deletion requests with completion evidence & holds | P0 | `governance`, `recordings` | `IMPLEMENTATION_PLAN` | `test_phase7_security_and_retention.py`, `test_phase8_backend_completeness.py` | Verified | Legal hold blocks, cascading delete & retention sweep verified |
| `FR-GOV-003` | Strict tenant isolation across records, media, search, analytics, exports, jobs | P0 | `tenancy` | `ADR-002` | `test_phase2..7` isolation & security suites | Verified | Cross-tenant isolation verified across all backend domains |
| `FR-GOV-004` | Honor revocation of recording access and block new sync until restored | P0 | `recordings`, `governance` | `IMPLEMENTATION_PLAN` | `test_recording_upload_dedup_revocation_and_cross_tenant_isolation` | Verified | Immediate block on `device_sync` after revoke verified |
| `FR-GOV-005` | Data minimization, access review support, privacy notice config | P0 | `governance` | `THREAT_MODEL` | `test_phase7_security_and_retention.py` | Verified | Governance endpoints & redaction verified; legal copy open |
| `FR-OPS-001` | Track tenant-scoped recording duration/size, processing state, retries, AI ops | P0 | `operations` | `ADR-001` | `test_operational_usage_and_capacity_safeguard_enforcement` | Verified | Tenant usage & AI cost metering verified |
| `FR-OPS-002` | Configurable upload/processing capacity safeguards with clear delay/reject reasons | P0 | `operations`, `recordings` | `ADR-003` | `test_operational_usage_and_capacity_safeguard_enforcement` | Verified | Upload/size/daily limits enforced with clear messages |
| `TEN-001..011` | Mandatory org ID, server-side tenant validation, RLS/central scoping, negative tests | P0 | `tenancy` | `ADR-002` | `test_phase2_isolation_and_rbac.py` | Verified | Phase 2 negative cross-tenant & RLS policy verified |
| `JOB-001..010` | Durable job IDs, outbox handoff, idempotency, bounded retries, crash recovery | P0 | `operations`, `ai_intelligence` | `ADR-003` | `test_worker_retry_dead_letter_lease_recovery_and_webhook_idempotency` | Verified | Bounded retries, dead-letter & stale lease recovery verified |
| `API-001..010` | Auth, server authz, validation, error envelope, OpenAPI, pagination, rate limits | P0 | `services/api` | `ADR-001` | Full `pytest` + `test_phase8_backend_completeness.py` & `export_openapi.py` | Verified | Auth/me, CRUD, OpenAPI, pagination, 429 rate limits & envelopes verified |
| `SEC-001..015` | TLS, secret hygiene, private signed storage, injection/IDOR/CSRF defense, backups | P0 | Cross-cutting | `THREAT_MODEL` | `test_phase7_security_and_retention.py` & `BACKUP_RESTORE.md` | Verified | Headers, SQLi, IDOR, signed storage, retention & docs verified |

---

## Deferred / Pending Owner-Approval Items

| ID | Summary | Priority | Status | Notes |
|---|---|---|---|---|
| `WEB-001..012` | Next.js Web Workspace UI | P0 | **Deferred** (per `ADR-004`) | Owner will supply UI/UX designs after backend completion |
| `AND-001..012` | Android Employee App | P0 | **Deferred** (per `ADR-004`) | Awaits backend completion & Kotlin/device matrix confirmation |
| `FR-CTI-001`, `FR-INT-001` | Live Cloud Telephony Provider Connector | P1 (pilot-gated P0) | **Blocked** | No pilot telephony vendor selected yet; webhook contract built in Phase 5 |
| `PROPOSED-CRM-009` | Call-Log Contact Timeline aggregation support | P0/P1 | **Verified (Backend)** | `GET /api/v1/calls`, `GET /api/v1/calls/{id}?include_timeline=true`, & timeline API verified |
| `PROPOSED-CALL-007`, `PROPOSED-AI-008`, `PROPOSED-AN-004`, `PROPOSED-MOB-004`, `PROPOSED-INT-003` | CallOS-discovered enhancements | P1/P2 | **Not Started** (`PROPOSED`) | Pending explicit product-owner prioritization |
