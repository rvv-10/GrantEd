"""Queries for sources."""

from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.sources.models import Source


def get_sources(session: Session, ids: Iterable[str]) -> dict[str, Source]:
    found = session.scalars(select(Source).where(Source.id.in_(sorted(ids))))
    return {source.id: source for source in found}
