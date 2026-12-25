"""Queries for colleges."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.institutions.models import Institution, SchemeInstitution


def list_institutions(session: Session) -> Sequence[Institution]:
    return session.scalars(select(Institution)).all()


def list_participation(session: Session) -> Sequence[SchemeInstitution]:
    return session.scalars(select(SchemeInstitution)).all()
