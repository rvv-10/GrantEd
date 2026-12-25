"""Queries for colleges."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.institutions.models import Institution, Organisation, SchemeInstitution


def list_institutions(session: Session) -> Sequence[Institution]:
    return session.scalars(select(Institution)).all()


def get_organisation_names(session: Session) -> dict[str, str]:
    return {row.id: row.name for row in session.scalars(select(Organisation))}


def list_participation(session: Session) -> Sequence[SchemeInstitution]:
    return session.scalars(select(SchemeInstitution)).all()
