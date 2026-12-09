"""Sliding-window API rate limiter with Redis support and in-memory fallback (SRS §7.2)."""

from __future__ import annotations

import math
import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable

from fastapi import Request

from dialnest_api.core.config import Settings
from dialnest_api.core.errors import RateLimitError


class SlidingWindowRateLimiter:
    """Thread-safe sliding-window limiter backed by memory or Redis."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, *, max_requests: int, window_seconds: int = 60) -> None:
        """Raise RateLimitError if key exceeds max_requests inside window_seconds."""
        if not self._settings.RATE_LIMIT_ENABLED or max_requests <= 0:
            return

        if self._settings.APP_ENV != "test" and self._settings.REDIS_URL.strip():
            allowed, retry_after = self._check_redis(
                key, max_requests=max_requests, window_seconds=window_seconds
            )
            if allowed is not None:
                if not allowed:
                    raise RateLimitError(
                        "Too many requests. Please slow down and retry shortly.",
                        headers={"Retry-After": str(retry_after)},
                    )
                return

        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._buckets[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= max_requests:
                retry_after = max(1, math.ceil(q[0] + window_seconds - now))
                raise RateLimitError(
                    "Too many requests. Please slow down and retry shortly.",
                    headers={"Retry-After": str(retry_after)},
                )
            q.append(now)
            # Keep memory bounded if many distinct keys accumulate
            if len(self._buckets) > 4096:
                stale_keys = [
                    k for k, vals in self._buckets.items() if not vals or vals[-1] < cutoff
                ]
                for stale in stale_keys[:1024]:
                    del self._buckets[stale]

    def _check_redis(
        self, key: str, *, max_requests: int, window_seconds: int
    ) -> tuple[bool | None, int]:
        try:
            from redis import Redis

            bucket_id = int(time.time() // window_seconds)
            redis_key = f"dialnest:rl:{key}:{bucket_id}"
            client = Redis.from_url(
                self._settings.REDIS_URL, socket_connect_timeout=1, socket_timeout=1
            )
            try:
                count = int(client.incr(redis_key))  # type: ignore[arg-type]
                if count == 1:
                    client.expire(redis_key, window_seconds)
                if count > max_requests:
                    ttl = int(client.ttl(redis_key) or window_seconds)  # type: ignore[arg-type]
                    return False, max(1, ttl)
                return True, 0
            finally:
                client.close()
        except Exception:
            return None, 0


def rate_limit(
    bucket: str,
    *,
    limit_attr: str = "RATE_LIMIT_DEFAULT_PER_MINUTE",
    window_seconds: int = 60,
) -> Callable[[Request], None]:
    """Build a FastAPI dependency enforcing per-bucket sliding-window rate limits."""

    def _dependency(request: Request) -> None:
        settings: Settings = request.app.state.settings
        limiter: SlidingWindowRateLimiter | None = getattr(request.app.state, "rate_limiter", None)
        if limiter is None:
            limiter = SlidingWindowRateLimiter(settings)
            request.app.state.rate_limiter = limiter

        max_requests = int(getattr(settings, limit_attr, settings.RATE_LIMIT_DEFAULT_PER_MINUTE))
        org_hint = request.headers.get("X-Organization-Id", "global").strip()[:64] or "global"
        client_host = request.client.host if request.client else "unknown"
        key = f"{bucket}:{org_hint}:{client_host}"
        limiter.check(key, max_requests=max_requests, window_seconds=window_seconds)

    return _dependency
