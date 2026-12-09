"""Structured JSON logging with request correlation and PII/secret redaction."""

from __future__ import annotations

import contextvars
import json
import logging
import re
from datetime import UTC, datetime
from typing import Any

_request_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="-")
_tenant_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar("tenant_id", default="-")

_SENSITIVE_KEY_PATTERN = re.compile(
    r"(password|secret|token|authorization|api_key|access_key|signed_url|transcript|audio)",
    re.IGNORECASE,
)


def set_request_id(request_id: str) -> contextvars.Token[str]:
    return _request_id_ctx.set(request_id)


def reset_request_id(token: contextvars.Token[str]) -> None:
    _request_id_ctx.reset(token)


def get_request_id() -> str:
    return _request_id_ctx.get()


def set_tenant_id(tenant_id: str) -> contextvars.Token[str]:
    return _tenant_id_ctx.set(tenant_id)


def reset_tenant_id(token: contextvars.Token[str]) -> None:
    _tenant_id_ctx.reset(token)


def get_tenant_id() -> str:
    return _tenant_id_ctx.get()


def redact_mapping(payload: dict[str, Any]) -> dict[str, Any]:
    """Redact sensitive keys recursively before logging."""
    sanitized: dict[str, Any] = {}
    for key, value in payload.items():
        if _SENSITIVE_KEY_PATTERN.search(key):
            sanitized[key] = "[REDACTED]"
        elif isinstance(value, dict):
            sanitized[key] = redact_mapping(value)
        else:
            sanitized[key] = value
    return sanitized


class JsonLogFormatter(logging.Formatter):
    """Structured JSON formatter injecting correlation & tenant identifiers."""

    def format(self, record: logging.LogRecord) -> str:
        log_record: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": get_request_id(),
            "organization_id": get_tenant_id(),
            "message": record.getMessage(),
        }
        extra = getattr(record, "extra_data", None)
        if isinstance(extra, dict):
            log_record["context"] = redact_mapping(extra)
        if record.exc_info:
            exc_cls = record.exc_info[0]
            log_record["exception_type"] = exc_cls.__name__ if exc_cls else "Error"
        return json.dumps(log_record, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger for structured JSON output."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonLogFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
