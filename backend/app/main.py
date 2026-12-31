"""Builds the FastAPI app.

Run it from backend/:  GRANTED_ENVIRONMENT=development uvicorn app.main:create_app --factory
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import OperationalError, TimeoutError

from app.api.v1.router import router
from app.core.database import make_engine, make_read_only
from app.core.logging import configure_logging
from app.core.memory import Memory
from app.core.requests import (
    RequestLogMiddleware,
    explain_invalid_request,
    explain_no_database,
)
from app.core.settings import Settings, load_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """A function, not a global, so importing this file has no side effects and tests stay apart."""
    settings = settings or load_settings()
    configure_logging(settings.log_level)
    engine = make_engine(settings)

    @asynccontextmanager
    async def close_connections_at_the_end(app: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(title="GrantEd API", version="0.1.0", lifespan=close_connections_at_the_end)
    app.state.settings = settings
    app.state.engine = make_read_only(engine)
    app.state.memory = Memory()
    app.add_middleware(RequestLogMiddleware)
    app.add_exception_handler(RequestValidationError, explain_invalid_request)
    app.add_exception_handler(OperationalError, explain_no_database)
    app.add_exception_handler(TimeoutError, explain_no_database)  # every connection is in use
    app.include_router(router)
    return app
