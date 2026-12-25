"""Builds the FastAPI app.

Run it from backend/:  GRANTED_ENVIRONMENT=development uvicorn app.main:create_app --factory
"""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.v1.router import router
from app.core.logging import configure_logging
from app.core.requests import RequestLogMiddleware, explain_invalid_request
from app.core.settings import Settings, load_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """A function, not a global, so importing this file has no side effects and tests stay apart."""
    settings = settings or load_settings()
    configure_logging(settings.log_level)
    app = FastAPI(title="GrantEd API", version="0.1.0")
    app.state.settings = settings
    app.add_middleware(RequestLogMiddleware)
    app.add_exception_handler(RequestValidationError, explain_invalid_request)
    app.include_router(router)
    return app
