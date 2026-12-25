"""What a route can ask for."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.settings import Settings


def read_only_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session


def current_settings(request: Request) -> Settings:
    return request.app.state.settings


ReadOnlySession = Annotated[Session, Depends(read_only_session)]
CurrentSettings = Annotated[Settings, Depends(current_settings)]
