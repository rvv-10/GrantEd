"""Queries for sources and evidence. No decisions here."""

from collections.abc import Iterable, Sequence
from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.sources.models import Evidence, Source, SourceCheck


def get_sources(session: Session, ids: Iterable[str]) -> dict[str, Source]:
    found = session.scalars(select(Source).where(Source.id.in_(sorted(ids))))
    return {source.id: source for source in found}


def get_last_checks(session: Session, ids: Iterable[str]) -> dict[str, date]:
    rows = session.execute(
        select(SourceCheck.source_id, func.max(SourceCheck.checked_on))
        .where(SourceCheck.source_id.in_(sorted(ids)))
        .group_by(SourceCheck.source_id)
    )
    return {source_id: checked_on for source_id, checked_on in rows}


def list_evidence(
    session: Session, scheme_id: str, version_ids: Iterable[int]
) -> Sequence[Evidence]:
    """Facts about these versions, and facts about the scheme in every year."""
    return session.scalars(
        select(Evidence)
        .where(
            Evidence.scheme_id == scheme_id,
            or_(
                Evidence.scheme_version_id.is_(None),
                Evidence.scheme_version_id.in_(sorted(version_ids)),
            ),
        )
        .order_by(Evidence.id)
    ).all()
