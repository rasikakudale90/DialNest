"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from dialnest_api import __version__
from dialnest_api.core.config import Settings, get_settings, validate_startup_configuration
from dialnest_api.core.errors import register_exception_handlers
from dialnest_api.core.logging import configure_logging
from dialnest_api.infrastructure.db import create_db_engine, create_session_factory
from dialnest_api.infrastructure.rate_limiter import SlidingWindowRateLimiter
from dialnest_api.transport.middleware import RequestContextMiddleware
from dialnest_api.transport.v1.router import api_v1_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the DialNest FastAPI application."""
    cfg = settings or get_settings()
    validate_startup_configuration(cfg)
    configure_logging(cfg.LOG_LEVEL)

    app = FastAPI(
        title=f"{cfg.APP_NAME} API",
        version=__version__,
        openapi_url=f"{cfg.API_V1_PREFIX}/openapi.json",
        docs_url=f"{cfg.API_V1_PREFIX}/docs",
        redoc_url=None,
    )

    app.state.settings = cfg
    app.state.rate_limiter = SlidingWindowRateLimiter(cfg)
    engine = create_db_engine(cfg)
    app.state.db_engine = engine
    app.state.db_session_factory = create_session_factory(engine)

    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "X-Organization-Id",
            "X-Request-ID",
            "Idempotency-Key",
        ],
    )

    register_exception_handlers(app)
    app.include_router(api_v1_router, prefix=cfg.API_V1_PREFIX)
    return app


app = create_app()
