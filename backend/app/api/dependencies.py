"""What a route can ask for."""

from collections.abc import Iterator
from datetime import date, datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.settings import Settings


def read_only_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session


def current_settings(request: Request) -> Settings:
    return request.app.state.settings


def today() -> date:
    """The date in Ireland, north and south. In summer, UTC is still on yesterday until 1 am."""
    return datetime.now(ZoneInfo("Europe/Dublin")).date()


ReadOnlySession = Annotated[Session, Depends(read_only_session)]
CurrentSettings = Annotated[Settings, Depends(current_settings)]
Today = Annotated[date, Depends(today)]
