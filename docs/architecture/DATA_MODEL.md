# DialNest Data Model & Tenancy Rules

## Core Entity Groups (Migrations `0001` – `0006`)

- **Identity & Tenancy:** `users`, `organizations`, `teams` (hierarchical tree), `roles`, `role_permissions`, `organization_memberships`, `membership_roles`, `invitations`, `platform_support_grants`, `audit_events`.
- **Universal CRM:** `pipelines`, `pipeline_stages`, `accounts`, `contacts`, `leads`, `opportunities` (`amount_minor` + `currency_code`), `stage_history`, `activities`, `tasks`, `call_dispositions`, `excluded_phone_numbers`.
- **Recordings & AI:** `device_recording_authorizations`, `calls`, `recordings`, `processing_jobs` (outbox/lease), `ai_analysis_runs`, `transcripts`, `transcript_segments`, `ai_insights`, `review_decisions`, `ai_autonomy_policies`, `ai_approval_queue`, `provider_webhook_events`.
- **Notifications, Ops & Governance:** `notifications`, `notification_delivery_attempts`, `notification_preferences`, `realtime_events`, `tenant_capacity_policies`, `retention_policies`, `deletion_requests`.

## Enforcement Rules
- Every tenant-owned table includes `organization_id` (`NOT NULL`, indexed) and PostgreSQL RLS policies bound to transaction-local `app.current_organization_id`.
- Financial amounts use `BigInteger` minor units (`amount_minor`) + ISO currency (`INR`).
- Timestamps are stored in UTC (`DateTime(timezone=True)`).
