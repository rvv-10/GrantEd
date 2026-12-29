"""What happens around every request: one safe log line, and errors that repeat no answers."""

import logging
import time
import traceback

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger("granted.requests")

MOST_ERRORS_LISTED = 20  # or a small bad request gets a reply many times its size


class RequestLogMiddleware:
    """Logs method, handler, status and time. Never the body, query string, headers or IP address.

    It also catches unexpected errors. Left alone, the server would log the error's message, and a
    message can quote the data that caused it. This logs the error's type and where it happened.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = time.perf_counter()
        status = 0

        async def remember_status(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, remember_status)
        except Exception as exc:
            logger.error("unexpected %s at %s", type(exc).__name__, where(exc))
            if status == 0:  # nothing sent yet, so a clean error can still go out
                response = JSONResponse({"detail": "Something went wrong."}, status_code=500)
                await response(scope, receive, remember_status)
        milliseconds = (time.perf_counter() - started) * 1000
        logger.info("%s %s %s %.0fms", scope["method"], handler(scope), status, milliseconds)


def handler(scope: Scope) -> str:
    """The function that answered, such as health.read_health. Never the path: it's user input."""
    endpoint = scope.get("endpoint")
    if endpoint is None:
        return "(no route)"
    return f"{endpoint.__module__.rsplit('.', 1)[-1]}.{endpoint.__name__}"


def where(exc: Exception) -> str:
    """File, line and function of each step, without the source line or the message."""
    frames = traceback.extract_tb(exc.__traceback__)[-5:]
    return " > ".join(f"{f.filename.rsplit('/', 1)[-1]}:{f.lineno} {f.name}" for f in frames)


async def explain_invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    """A 422 that says which field is wrong and why, without sending the answer back."""
    errors = [
        {"field": list(e["loc"]), "problem": e["type"], "message": e["msg"]}
        for e in exc.errors()[:MOST_ERRORS_LISTED]
    ]
    return JSONResponse({"detail": errors}, status_code=422)


async def explain_no_database(request: Request, exc: OperationalError) -> JSONResponse:
    logger.error("the database can't be reached")
    return JSONResponse(
        {"detail": "GrantEd's data isn't available right now. Please try again soon."},
        status_code=503,
    )
