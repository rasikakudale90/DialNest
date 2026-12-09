"""Phase 5 schema: calls, device auth, recordings, outbox jobs, transcripts, AI, approvals, RLS.

Revision ID: 20261209_0004
Revises: 20261209_0003
Create Date: 2026-12-09
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261209_0004"
down_revision: str | Sequence[str] | None = "20261209_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_PHASE5_TENANT_TABLES = (
    "device_recording_authorizations",
    "calls",
    "recordings",
    "processing_jobs",
    "ai_analysis_runs",
    "transcripts",
    "transcript_segments",
    "ai_insights",
    "review_decisions",
    "ai_autonomy_policies",
    "ai_approval_queue",
    "provider_webhook_events",
)


def upgrade() -> None:
    op.create_table(
        "device_recording_authorizations",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "membership_id",
            sa.Uuid(),
            sa.ForeignKey("organization_memberships.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(24), nullable=False, server_default="revoked"),
        sa.Column("supported_exposure", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("device_brand", sa.String(80), nullable=True),
        sa.Column("device_model", sa.String(80), nullable=True),
        sa.Column("android_sdk", sa.Integer(), nullable=True),
        sa.Column("app_version", sa.String(40), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("organization_id", "membership_id", name="uq_device_auth_org_member"),
    )

    op.create_table(
        "calls",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "membership_id",
            sa.Uuid(),
            sa.ForeignKey("organization_memberships.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "team_id",
            sa.Uuid(),
            sa.ForeignKey("teams.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("direction", sa.String(24), nullable=False),
        sa.Column("phone_number", sa.String(32), nullable=False),
        sa.Column("normalized_phone", sa.String(24), nullable=True),
        sa.Column("sim_slot", sa.String(24), nullable=True),
        sa.Column("device_model", sa.String(80), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source", sa.String(32), nullable=False, server_default="sim_metadata"),
        sa.Column("unavailable_fields", sa.JSON(), nullable=False),
        sa.Column(
            "contact_id",
            sa.Uuid(),
            sa.ForeignKey("contacts.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "lead_id",
            sa.Uuid(),
            sa.ForeignKey("leads.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "opportunity_id",
            sa.Uuid(),
            sa.ForeignKey("opportunities.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("disposition", sa.String(64), nullable=False, server_default="Not set"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("follow_up_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_calls_org_occurred", "calls", ["organization_id", "occurred_at"])
    op.create_index("ix_calls_org_phone", "calls", ["organization_id", "normalized_phone"])

    op.create_table(
        "recordings",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "uploaded_by_membership_id",
            sa.Uuid(),
            sa.ForeignKey("organization_memberships.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "team_id",
            sa.Uuid(),
            sa.ForeignKey("teams.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "call_id",
            sa.Uuid(),
            sa.ForeignKey("calls.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("match_status", sa.String(32), nullable=False, server_default="unmatched"),
        sa.Column("match_confidence", sa.Float(), nullable=True),
        sa.Column("source", sa.String(32), nullable=False, server_default="manual_import"),
        sa.Column("storage_key", sa.String(255), nullable=False, unique=True),
        sa.Column("original_filename_sanitized", sa.String(200), nullable=False),
        sa.Column("mime_type", sa.String(64), nullable=False),
        sa.Column("byte_size", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("sha256_checksum", sa.String(64), nullable=True),
        sa.Column("upload_state", sa.String(24), nullable=False, server_default="pending"),
        sa.Column("processing_state", sa.String(32), nullable=False, server_default="not_queued"),
        sa.Column("review_state", sa.String(32), nullable=False, server_default="not_required"),
        sa.Column("retention_state", sa.String(32), nullable=False, server_default="active"),
        sa.Column("failure_category", sa.String(64), nullable=True),
        sa.Column("failure_reason", sa.String(400), nullable=True),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("organization_id", "idempotency_key", name="uq_recordings_org_idem"),
    )
    op.create_index(
        "ix_recordings_org_sha256", "recordings", ["organization_id", "sha256_checksum"]
    )
    op.create_index(
        "ix_recordings_org_proc_state", "recordings", ["organization_id", "processing_state"]
    )

    op.create_table(
        "processing_jobs",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "recording_id",
            sa.Uuid(),
            sa.ForeignKey("recordings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "job_type", sa.String(48), nullable=False, server_default="recording_ai_pipeline"
        ),
        sa.Column("idempotency_key", sa.String(160), nullable=False, unique=True),
        sa.Column("status", sa.String(32), nullable=False, server_default="pending_dispatch"),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("next_retry_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("lease_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("heartbeat_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error_category", sa.String(64), nullable=True),
        sa.Column("last_error_message", sa.String(400), nullable=True),
        sa.Column("request_id", sa.String(64), nullable=False, server_default="-"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_jobs_org_status", "processing_jobs", ["organization_id", "status"])
    op.create_index("ix_jobs_status_lease", "processing_jobs", ["status", "lease_expires_at"])

    op.create_table(
        "ai_analysis_runs",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "recording_id",
            sa.Uuid(),
            sa.ForeignKey("recordings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("provider", sa.String(32), nullable=False),
        sa.Column("model_id", sa.String(80), nullable=False),
        sa.Column("prompt_version", sa.String(40), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="running"),
        sa.Column("input_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("output_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("audio_seconds_billed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("estimated_cost_inr_minor", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error_message", sa.String(400), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "transcripts",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "recording_id",
            sa.Uuid(),
            sa.ForeignKey("recordings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("language_code", sa.String(24), nullable=False, server_default="en-IN"),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("corrected_text", sa.Text(), nullable=True),
        sa.Column("corrected_by_user_id", sa.Uuid(), nullable=True),
        sa.Column("corrected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "model_run_id",
            sa.Uuid(),
            sa.ForeignKey("ai_analysis_runs.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("organization_id", "recording_id", name="uq_transcripts_org_recording"),
    )

    op.create_table(
        "transcript_segments",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "transcript_id",
            sa.Uuid(),
            sa.ForeignKey("transcripts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("segment_index", sa.Integer(), nullable=False),
        sa.Column("speaker_label", sa.String(24), nullable=False, server_default="unknown"),
        sa.Column("start_ms", sa.Integer(), nullable=False),
        sa.Column("end_ms", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("corrected_text", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("is_uncertain", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index(
        "ix_segments_org_transcript",
        "transcript_segments",
        ["organization_id", "transcript_id", "segment_index"],
    )

    op.create_table(
        "ai_insights",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "recording_id",
            sa.Uuid(),
            sa.ForeignKey("recordings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "analysis_run_id",
            sa.Uuid(),
            sa.ForeignKey("ai_analysis_runs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("insight_type", sa.String(48), nullable=False),
        sa.Column("content_text", sa.Text(), nullable=False),
        sa.Column("claim_kind", sa.String(24), nullable=False, server_default="extracted"),
        sa.Column("confidence_label", sa.String(32), nullable=False, server_default="medium"),
        sa.Column("needs_review", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("evidence_segment_ids", sa.JSON(), nullable=False),
        sa.Column("human_override_text", sa.Text(), nullable=True),
        sa.Column("is_human_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_insights_org_recording", "ai_insights", ["organization_id", "recording_id"])

    op.create_table(
        "review_decisions",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("target_type", sa.String(32), nullable=False),
        sa.Column("target_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_run_id", sa.Uuid(), nullable=True),
        sa.Column("reviewer_user_id", sa.Uuid(), nullable=False),
        sa.Column("old_value", sa.Text(), nullable=False),
        sa.Column("new_value", sa.Text(), nullable=False),
        sa.Column("reason", sa.String(300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "ai_autonomy_policies",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("action_class", sa.String(48), nullable=False),
        sa.Column("autonomy_mode", sa.String(32), nullable=False, server_default="review_required"),
        sa.Column("confidence_threshold", sa.Float(), nullable=False, server_default="0.75"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("organization_id", "action_class", name="uq_ai_policy_org_action"),
    )

    op.create_table(
        "ai_approval_queue",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "recording_id",
            sa.Uuid(),
            sa.ForeignKey("recordings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("action_class", sa.String(48), nullable=False),
        sa.Column("action_type", sa.String(48), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="pending"),
        sa.Column("proposed_payload", sa.JSON(), nullable=False),
        sa.Column("approved_payload", sa.JSON(), nullable=True),
        sa.Column("evidence_segment_ids", sa.JSON(), nullable=False),
        sa.Column("confidence_label", sa.String(32), nullable=False, server_default="medium"),
        sa.Column("reviewed_by_user_id", sa.Uuid(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ai_approval_org_status", "ai_approval_queue", ["organization_id", "status"])

    op.create_table(
        "provider_webhook_events",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("provider", sa.String(64), nullable=False),
        sa.Column("external_event_id", sa.String(160), nullable=False),
        sa.Column("event_type", sa.String(64), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="accepted"),
        sa.Column("payload_sanitized", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "organization_id", "provider", "external_event_id", name="uq_webhook_org_provider_ext"
        ),
    )

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for table in _PHASE5_TENANT_TABLES:
            op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
            op.execute(
                f"""
                CREATE POLICY tenant_isolation_{table} ON {table}
                USING (
                    current_setting('app.current_organization_id', true) IS NOT NULL
                    AND organization_id = current_setting('app.current_organization_id', true)::uuid
                )
                WITH CHECK (
                    current_setting('app.current_organization_id', true) IS NOT NULL
                    AND organization_id = current_setting('app.current_organization_id', true)::uuid
                );
                """
            )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for table in _PHASE5_TENANT_TABLES:
            op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{table} ON {table};")

    for table in reversed(_PHASE5_TENANT_TABLES):
        op.drop_table(table)
