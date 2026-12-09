"""Harden all PostgreSQL RLS policies with NULLIF(..., '') to safely handle empty GUCs.

Revision ID: 20261209_0008
Revises: 20261209_0007
Create Date: 2026-12-09
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "20261209_0008"
down_revision: str | Sequence[str] | None = "20261209_0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ALL_TENANT_TABLES = (
    # Phase 2
    "teams",
    "roles",
    "role_permissions",
    "organization_memberships",
    "membership_roles",
    "invitations",
    "platform_support_grants",
    # Phase 3
    "pipelines",
    "pipeline_stages",
    "accounts",
    "contacts",
    "leads",
    "opportunities",
    "stage_history",
    "activities",
    "tasks",
    "call_dispositions",
    "excluded_phone_numbers",
    # Phase 5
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
    # Phase 6
    "notifications",
    "notification_delivery_attempts",
    "notification_preferences",
    "realtime_events",
    "tenant_capacity_policies",
    # Phase 7
    "retention_policies",
    "deletion_requests",
    # Phase 8
    "integration_connections",
)


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    for table in _ALL_TENANT_TABLES:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{table} ON {table};")
        op.execute(
            f"""
            CREATE POLICY tenant_isolation_{table} ON {table}
            USING (
                organization_id = NULLIF(
                    current_setting('app.current_organization_id', true), ''
                )::uuid
            )
            WITH CHECK (
                organization_id = NULLIF(
                    current_setting('app.current_organization_id', true), ''
                )::uuid
            );
            """
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return

    for table in _ALL_TENANT_TABLES:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{table} ON {table};")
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
