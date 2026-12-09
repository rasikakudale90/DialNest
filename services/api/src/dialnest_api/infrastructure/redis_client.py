"""Redis client and readiness probe."""

from __future__ import annotations

from redis import Redis

from dialnest_api.core.config import Settings, get_settings


def check_redis_health(settings: Settings | None = None) -> bool:
    """Verify Redis connectivity with a short timeout."""
    cfg = settings or get_settings()
    try:
        client = Redis.from_url(cfg.REDIS_URL, socket_connect_timeout=2, socket_timeout=2)
        try:
            return bool(client.ping())
        finally:
            client.close()
    except Exception:
        return False
