"""Alembic migration environment reading DATABASE_URL from DialNest Settings."""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from dialnest_api.core.config import get_settings
from dialnest_api.infrastructure import models as _models  # noqa: F401
from dialnest_api.infrastructure import models_crm as _models_crm  # noqa: F401
from dialnest_api.infrastructure import models_governance as _models_gov  # noqa: F401
from dialnest_api.infrastructure import models_ops as _models_ops  # noqa: F401
from dialnest_api.infrastructure import models_recordings as _models_rec  # noqa: F401
from dialnest_api.infrastructure.db import Base
from sqlalchemy import engine_from_config, pool

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _get_database_url() -> str:
    return get_settings().DATABASE_URL


def run_migrations_offline() -> None:
    context.configure(
        url=_get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    section = config.get_section(config.config_ini_section, {})
    section["sqlalchemy.url"] = _get_database_url()
    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
