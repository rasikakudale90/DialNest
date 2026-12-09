"""Pure ASGI request correlation and structured access logging middleware."""

from __future__ import annotations

import logging
import time
import uuid

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from dialnest_api.core.logging import reset_request_id, set_request_id

logger = logging.getLogger("dialnest.http")


class RequestContextMiddleware:
    """Attach correlation ID to request context and response headers without BaseHTTPMiddleware."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        raw_id = headers.get(b"x-request-id", b"").decode("latin-1").strip()
        request_id = raw_id[:64] if raw_id else uuid.uuid4().hex
        token = set_request_id(request_id)
        start = time.perf_counter()
        status_code = 500

        async def send_wrapper(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
                raw_headers: list[tuple[bytes, bytes]] = list(message.get("headers", []))
                raw_headers = [
                    (k, v)
                    for k, v in raw_headers
                    if k.lower()
                    not in {
                        b"x-request-id",
                        b"x-content-type-options",
                        b"x-frame-options",
                        b"referrer-policy",
                    }
                ]
                raw_headers.extend(
                    [
                        (b"x-request-id", request_id.encode("latin-1")),
                        (b"x-content-type-options", b"nosniff"),
                        (b"x-frame-options", b"DENY"),
                        (b"referrer-policy", b"no-referrer"),
                    ]
                )
                message = {**message, "headers": raw_headers}
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            logger.info(
                "HTTP request completed",
                extra={
                    "extra_data": {
                        "method": scope.get("method", ""),
                        "path": scope.get("path", ""),
                        "status_code": status_code,
                        "duration_ms": elapsed_ms,
                    }
                },
            )
            reset_request_id(token)
