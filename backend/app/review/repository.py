"""Queries for the admin page. No decisions here.

These are the only queries that return records nobody has verified or published, so nothing outside
this module may use them. A test enforces that.
"""

from collections.abc import Sequence

from sqlalchemy import Row, select
from sqlalchemy.orm import Session

from app.schemes.models import Scheme, SchemeVersion
from app.sources.models import Evidence, Source, SourceCheck


def list_every_version(session: Session) -> Sequence[Row[tuple[Scheme, SchemeVersion]]]:
    return session.execute(
        select(Scheme, SchemeVersion)
        .join(SchemeVersion, SchemeVersion.scheme_id == Scheme.id)
        .order_by(Scheme.name.collate("und-x-icu"), Scheme.id, SchemeVersion.year.desc())
    ).all()


def list_citations(session: Session) -> Sequence[Row[tuple[str, int | None, str]]]:
    """Which scheme cites which page. No version means the fact is about every year."""
    return session.execute(
        select(Evidence.scheme_id, Evidence.scheme_version_id, Evidence.source_id).distinct()
    ).all()


def list_checks(session: Session) -> Sequence[Row[tuple[Source, SourceCheck]]]:
    """Every time a page was read, oldest first."""
    return session.execute(
        select(Source, SourceCheck)
        .join(SourceCheck, SourceCheck.source_id == Source.id)
        .order_by(SourceCheck.checked_on, SourceCheck.source_id, SourceCheck.checked_by)
    ).all()
