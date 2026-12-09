"""Tests for Celery worker configuration and health task."""

from __future__ import annotations

from dialnest_worker.celery_app import celery_app
from dialnest_worker.tasks.health import ping


def test_celery_app_config_enforces_safe_ack_and_json() -> None:
    assert celery_app.conf.task_serializer == "json"
    assert celery_app.conf.task_acks_late is True
    assert celery_app.conf.worker_prefetch_multiplier == 1


def test_ping_task_returns_ok() -> None:
    assert ping.run() == {"status": "ok", "service": "dialnest-worker"}
