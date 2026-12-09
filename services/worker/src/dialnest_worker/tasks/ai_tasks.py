"""Celery tasks invoking shared DialNest AI and recovery services."""

from __future__ import annotations

import uuid

from dialnest_api.application.ai_service import (
    process_recording_job,
    reap_stale_processing_jobs,
)
from dialnest_api.core.config import get_settings
from dialnest_api.infrastructure.ai_provider import build_ai_provider
from dialnest_api.infrastructure.db import create_db_engine, create_session_factory
from dialnest_api.infrastructure.storage import build_storage_adapter

from dialnest_worker.celery_app import celery_app


@celery_app.task(name="dialnest.ai.process_recording")
def run_recording_ai_pipeline(job_id: str) -> dict[str, str]:
    """Execute a durable recording AI job inside a clean database transaction."""
    settings = get_settings()
    engine = create_db_engine(settings)
    factory = create_session_factory(engine)
    storage = build_storage_adapter(settings)
    ai_provider = build_ai_provider(settings)

    session = factory()
    try:
        job = process_recording_job(
            session,
            job_id=uuid.UUID(job_id),
            storage=storage,
            ai_provider=ai_provider,
        )
        session.commit()
        return {"job_id": str(job.id), "status": job.status}
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
        engine.dispose()


@celery_app.task(name="dialnest.ai.reap_stale_jobs")
def reap_stale_jobs_task() -> dict[str, int]:
    """Recover crashed worker jobs whose lease expired."""
    settings = get_settings()
    engine = create_db_engine(settings)
    factory = create_session_factory(engine)
    session = factory()
    try:
        recovered = reap_stale_processing_jobs(session)
        session.commit()
        return {"recovered": recovered}
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
        engine.dispose()
