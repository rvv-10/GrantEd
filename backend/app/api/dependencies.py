"""What a route can ask for."""

from collections.abc import Callable
from datetime import date, datetime
from functools import partial
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.settings import Settings


def read_only_sessions(request: Request) -> Callable[[], Session]:
    """A way to open a session, for a route to use with `with`.

    The route has to give the connection back before it returns. FastAPI still needs a worker
    thread after that, so if it closed the session itself, a busy moment would lock the API up:
    every thread would wait for a connection, and every connection for a thread.
    """
    state = request.app.state
    return partial(Session, state.engine, info={"memory": state.memory})


def current_settings(request: Request) -> Settings:
    return request.app.state.settings


def today() -> date:
    """The date in Ireland, north and south. In summer, UTC is still on yesterday until 1 am."""
    return datetime.now(ZoneInfo("Europe/Dublin")).date()


ReadOnlySessions = Annotated[Callable[[], Session], Depends(read_only_sessions)]
CurrentSettings = Annotated[Settings, Depends(current_settings)]
Today = Annotated[date, Depends(today)]
