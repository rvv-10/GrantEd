"""Queries for schemes. No decisions here."""

from collections.abc import Sequence

from sqlalchemy import Row, select
from sqlalchemy.orm import Session

from app.core.vocabulary import PublicationStatus, VerificationStatus
from app.schemes.models import EligibilityRule, Scheme, SchemeVersion


def list_rules(
    session: Session, *, include_verified: bool
) -> Sequence[Row[tuple[Scheme, SchemeVersion, EligibilityRule]]]:
    """Every rule of every published version, one row per claimant.

    `include_verified` adds verified versions that nobody has published yet, for a preview.
    """
    allowed = SchemeVersion.publication_status == PublicationStatus.PUBLISHED
    if include_verified:
        allowed |= (SchemeVersion.publication_status == PublicationStatus.UNPUBLISHED) & (
            SchemeVersion.verification_status == VerificationStatus.VERIFIED
        )
    return session.execute(
        select(Scheme, SchemeVersion, EligibilityRule)
        .join(SchemeVersion, SchemeVersion.scheme_id == Scheme.id)
        .join(EligibilityRule, EligibilityRule.scheme_version_id == SchemeVersion.id)
        .where(allowed)
        .order_by(Scheme.name, SchemeVersion.year.desc(), EligibilityRule.claimant.desc())
    ).all()
