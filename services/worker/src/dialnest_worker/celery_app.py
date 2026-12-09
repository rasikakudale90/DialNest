"""Celery application configured from shared environment settings."""

from __future__ import annotations

from celery import Celery
from dialnest_api.core.config import get_settings
from dialnest_api.core.logging import configure_logging


def create_celery_app() -> Celery:
    settings = get_settings()
    configure_logging(settings.LOG_LEVEL)

    app = Celery(
        "dialnest_worker",
        broker=settings.CELERY_BROKER_URL,
        backend=settings.CELERY_RESULT_BACKEND,
        include=["dialnest_worker.tasks.health", "dialnest_worker.tasks.ai_tasks"],
    )
    app.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        task_acks_late=True,
        worker_prefetch_multiplier=1,
        task_reject_on_worker_lost=True,
        broker_connection_retry_on_startup=True,
    )
    return app


celery_app = create_celery_app()
