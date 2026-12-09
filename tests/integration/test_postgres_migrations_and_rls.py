"""PostgreSQL-native Alembic schema parity & Row-Level Security verification (runs in CI)."""

from __future__ import annotations

import os
import uuid
from datetime import time

import pytest
from dialnest_api.infrastructure import models as _models  # noqa: F401
from dialnest_api.infrastructure import models_crm as _models_crm  # noqa: F401
from dialnest_api.infrastructure import models_governance as _models_gov  # noqa: F401
from dialnest_api.infrastructure import models_ops as _models_ops  # noqa: F401
from dialnest_api.infrastructure import models_recordings as _models_rec  # noqa: F401
from dialnest_api.infrastructure.db import Base
from sqlalchemy import create_engine, inspect, text

_DB_URL = os.environ.get("DATABASE_URL", "")
_IS_POSTGRES = _DB_URL.startswith("postgresql")


@pytest.mark.skipif(
    not _IS_POSTGRES,
    reason="PostgreSQL-only CI verification (SQLite runs full unit/API suite locally).",
)
def test_postgres_migrations_match_orm_and_rls_isolates_tenants() -> None:
    """Verify Alembic schema parity and database-layer PostgreSQL RLS enforcement."""
    engine = create_engine(_DB_URL)
    try:
        inspector = inspect(engine)
        db_tables = set(inspector.get_table_names())
        expected_tables = set(Base.metadata.tables.keys())
        missing = expected_tables - db_tables
        assert not missing, f"Missing tables after alembic upgrade head: {sorted(missing)}"

        # Prove PostgreSQL RLS blocks cross-tenant queries even via raw SQL under a NOBYPASSRLS role
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    DO $$
                    BEGIN
                        IF NOT EXISTS (
                            SELECT 1 FROM pg_roles WHERE rolname = 'dialnest_rls_probe'
                        ) THEN
                            CREATE ROLE dialnest_rls_probe
                                NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
                        END IF;
                    END
                    $$;
                    """
                )
            )
            conn.execute(text("GRANT USAGE ON SCHEMA public TO dialnest_rls_probe;"))
            conn.execute(
                text("GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA public TO dialnest_rls_probe;")
            )

            u_id = uuid.uuid4()
            org_a = uuid.uuid4()
            org_b = uuid.uuid4()
            conn.execute(
                text(
                    "INSERT INTO users (id, auth_subject, email, full_name, "
                    "is_platform_super_admin, is_active, created_at, updated_at) "
                    "VALUES (:id, :sub, :email, 'RLS User', false, true, NOW(), NOW())"
                ),
                {"id": u_id, "sub": f"rls-sub-{u_id}", "email": f"rls-{u_id}@example.com"},
            )
            for idx, oid in enumerate((org_a, org_b)):
                conn.execute(
                    text(
                        "INSERT INTO organizations (id, name, slug, lifecycle_state, "
                        "owner_user_id, locale, timezone, country_code, working_days, "
                        "working_start_time, working_end_time, created_at, updated_at) "
                        "VALUES (:id, :name, :slug, 'active', :uid, 'en-IN', "
                        "'Asia/Kolkata', 'IN', '[]'::json, :ws, :we, NOW(), NOW())"
                    ),
                    {
                        "id": oid,
                        "name": f"RLS Org {idx}",
                        "slug": f"rls-org-{oid}",
                        "uid": u_id,
                        "ws": time(9, 0),
                        "we": time(18, 0),
                    },
                )
                conn.execute(
                    text("SELECT set_config('app.current_organization_id', :oid, true)"),
                    {"oid": str(oid)},
                )
                conn.execute(
                    text(
                        "INSERT INTO contacts (id, organization_id, full_name, custom_fields, "
                        "is_archived, version, created_at, updated_at) "
                        "VALUES (:cid, :oid, :cname, '{}'::json, false, 1, NOW(), NOW())"
                    ),
                    {"cid": uuid.uuid4(), "oid": oid, "cname": f"Tenant Contact {idx}"},
                )

            # Switch to non-owner NOBYPASSRLS role and query under org_a context
            conn.execute(text("SET LOCAL ROLE dialnest_rls_probe;"))
            conn.execute(
                text("SELECT set_config('app.current_organization_id', :oid, true)"),
                {"oid": str(org_a)},
            )
            visible_orgs = {
                str(row[0])
                for row in conn.execute(text("SELECT organization_id FROM contacts")).fetchall()
            }
            assert visible_orgs == {str(org_a)}

            # With empty org context, zero rows are readable
            conn.execute(text("SELECT set_config('app.current_organization_id', '', true)"))
            assert conn.execute(text("SELECT count(*) FROM contacts")).scalar_one() == 0
    finally:
        engine.dispose()
