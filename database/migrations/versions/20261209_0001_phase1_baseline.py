"""Phase 1 baseline PostgreSQL extensions and schema metadata marker.

Revision ID: 20261209_0001
Revises:
Create Date: 2026-12-09
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "20261209_0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')


def downgrade() -> None:
    # Extensions are intentionally retained safely on downgrade.
    pass
