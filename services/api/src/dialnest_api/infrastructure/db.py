"""Database engine, session factory, and health probes."""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from dialnest_api.core.config import Settings, get_settings


class Base(DeclarativeBase):
    """Shared SQLAlchemy declarative base for DialNest."""


def create_db_engine(settings: Settings | None = None) -> Engine:
    cfg = settings or get_settings()
    if cfg.DATABASE_URL.startswith("sqlite"):
        return create_engine(cfg.DATABASE_URL, connect_args={"check_same_thread": False})
    return create_engine(
        cfg.DATABASE_URL,
        pool_pre_ping=True,
        pool_size=cfg.DATABASE_POOL_SIZE,
        max_overflow=cfg.DATABASE_MAX_OVERFLOW,
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def check_database_health(engine: Engine) -> bool:
    """Verify PostgreSQL connectivity using SELECT 1."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def get_db_session(factory: sessionmaker[Session]) -> Generator[Session]:
    session = factory()
    try:
        yield session
    finally:
        session.close()
