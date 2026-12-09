"""Phase 8 schema: integration_connections + RLS and processing_jobs.dispatched_at.

Revision ID: 20261209_0007
Revises: 20261209_0006
Create Date: 2026-12-09
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261209_0007"
down_revision: str | Sequence[str] | None = "20261209_0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "integration_connections",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("provider", sa.String(64), nullable=False),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("webhook_key_id", sa.String(64), nullable=True),
        sa.Column("config_json", sa.JSON(), nullable=False),
        sa.Column("updated_by_user_id", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("organization_id", "provider", name="uq_integrations_org_provider"),
    )
    op.create_index(
        "ix_integration_connections_org_id", "integration_connections", ["organization_id"]
    )

    op.add_column(
        "processing_jobs",
        sa.Column("dispatched_at", sa.DateTime(timezone=True), nullable=True),
    )

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("ALTER TABLE integration_connections ENABLE ROW LEVEL SECURITY;")
        op.execute(
            """
            CREATE POLICY tenant_isolation_integration_connections ON integration_connections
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
        op.execute(
            "DROP POLICY IF EXISTS tenant_isolation_integration_connections "
            "ON integration_connections;"
        )

    op.drop_column("processing_jobs", "dispatched_at")
    op.drop_index("ix_integration_connections_org_id", table_name="integration_connections")
    op.drop_table("integration_connections")
