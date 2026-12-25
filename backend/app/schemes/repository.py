"""Queries for schemes. No decisions here.

`include_verified` adds verified versions that nobody has published yet, for a preview. Every query
that finds a version goes through `_visible`, so there's one place to get this right.
"""

from collections.abc import Iterable, Sequence

from sqlalchemy import ColumnElement, Row, select
from sqlalchemy.orm import Session

from app.core.vocabulary import Category, Jurisdiction, PublicationStatus, VerificationStatus
from app.schemes.models import (
    AmountSchedule,
    ApplicationWindow,
    EligibilityRule,
    Scheme,
    SchemeRelationship,
    SchemeVersion,
)

# Dictionary order, the same on every server. Without it PostgreSQL uses the server's own language
# settings, and some put "SUSI" before "Student" because capitals come first.
BY_NAME = Scheme.name.collate("und-x-icu")


def _visible(*, include_verified: bool) -> ColumnElement[bool]:
    published = SchemeVersion.publication_status == PublicationStatus.PUBLISHED
    if not include_verified:
        return published
    return published | (
        (SchemeVersion.publication_status == PublicationStatus.UNPUBLISHED)
        & (SchemeVersion.verification_status == VerificationStatus.VERIFIED)
    )


def list_versions(
    session: Session,
    *,
    include_verified: bool,
    scheme_id: str | None = None,
    jurisdiction: Jurisdiction | None = None,
    category: Category | None = None,
) -> Sequence[Row[tuple[Scheme, SchemeVersion]]]:
    """Schemes by name, each with its visible versions, newest first."""
    query = (
        select(Scheme, SchemeVersion)
        .join(SchemeVersion, SchemeVersion.scheme_id == Scheme.id)
        .where(_visible(include_verified=include_verified))
        .order_by(BY_NAME, Scheme.id, SchemeVersion.year.desc())
    )
    if scheme_id is not None:
        query = query.where(Scheme.id == scheme_id)
    if jurisdiction is not None:
        query = query.where(Scheme.jurisdiction == jurisdiction)
    if category is not None:
        query = query.where(Scheme.category == category)
    return session.execute(query).all()


def get_visible_names(session: Session, *, include_verified: bool) -> dict[str, str]:
    """The name of every scheme that may be shown, by id."""
    return {
        scheme.id: scheme.name
        for scheme, _ in list_versions(session, include_verified=include_verified)
    }


def list_rules(
    session: Session, *, include_verified: bool
) -> Sequence[Row[tuple[Scheme, SchemeVersion, EligibilityRule]]]:
    """Every rule of every visible version, one row per claimant."""
    return session.execute(
        select(Scheme, SchemeVersion, EligibilityRule)
        .join(SchemeVersion, SchemeVersion.scheme_id == Scheme.id)
        .join(EligibilityRule, EligibilityRule.scheme_version_id == SchemeVersion.id)
        .where(_visible(include_verified=include_verified))
        .order_by(BY_NAME, Scheme.id, SchemeVersion.year.desc(), EligibilityRule.claimant.desc())
    ).all()


def list_rules_of(session: Session, version_ids: Iterable[int]) -> Sequence[EligibilityRule]:
    return session.scalars(
        select(EligibilityRule)
        .where(EligibilityRule.scheme_version_id.in_(sorted(version_ids)))
        .order_by(EligibilityRule.claimant.desc())  # student before parent
    ).all()


def list_windows(session: Session, version_ids: Iterable[int]) -> Sequence[ApplicationWindow]:
    return session.scalars(
        select(ApplicationWindow)
        .where(ApplicationWindow.scheme_version_id.in_(sorted(version_ids)))
        .order_by(
            ApplicationWindow.closes_on.nulls_last(),
            ApplicationWindow.applies_to.collate("und-x-icu"),
        )
    ).all()


def list_amounts(session: Session, version_ids: Iterable[int]) -> Sequence[AmountSchedule]:
    return session.scalars(
        select(AmountSchedule)
        .where(AmountSchedule.scheme_version_id.in_(sorted(version_ids)))
        .order_by(AmountSchedule.id)  # the order in the record
    ).all()


def list_relationships(session: Session, scheme_id: str) -> Sequence[SchemeRelationship]:
    return session.scalars(
        select(SchemeRelationship)
        .where(SchemeRelationship.scheme_id == scheme_id)
        .order_by(SchemeRelationship.relation_type, SchemeRelationship.related_scheme_id)
    ).all()
