"""Phase 7 schema: retention_policies, deletion_requests, and RLS.

Revision ID: 20261209_0006
Revises: 20261209_0005
Create Date: 2026-12-09
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261209_0006"
down_revision: str | Sequence[str] | None = "20261209_0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_PHASE7_TENANT_TABLES = ("retention_policies", "deletion_requests")


def upgrade() -> None:
    op.create_table(
        "retention_policies",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column("recording_retention_days", sa.Integer(), nullable=False, server_default="90"),
        sa.Column("transcript_retention_days", sa.Integer(), nullable=False, server_default="180"),
        sa.Column("audit_retention_days", sa.Integer(), nullable=False, server_default="365"),
        sa.Column("legal_hold_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("updated_by_user_id", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "deletion_requests",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column(
            "organization_id",
            sa.Uuid(),
            sa.ForeignKey("organizations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("requested_by_user_id", sa.Uuid(), nullable=False),
        sa.Column("target_type", sa.String(32), nullable=False),
        sa.Column("target_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="pending"),
        sa.Column("block_reason", sa.String(300), nullable=True),
        sa.Column("deleted_artifacts_summary", sa.JSON(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_deletion_requests_org", "deletion_requests", ["organization_id"])
    op.create_index("ix_deletion_requests_target", "deletion_requests", ["target_id"])

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for table in _PHASE7_TENANT_TABLES:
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
        for table in _PHASE7_TENANT_TABLES:
            op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{table} ON {table};")

    for table in reversed(_PHASE7_TENANT_TABLES):
        op.drop_table(table)
