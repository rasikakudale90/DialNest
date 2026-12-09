"""Worker health/ping task."""

from __future__ import annotations

from dialnest_worker.celery_app import celery_app


@celery_app.task(name="dialnest.health.ping")
def ping() -> dict[str, str]:
    """Lightweight worker health check task."""
    return {"status": "ok", "service": "dialnest-worker"}
