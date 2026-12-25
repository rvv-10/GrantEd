"""Tables: schemes, scheme_versions and what hangs off them (docs/database.md)."""

from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    SmallInteger,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, MissingValues, one_of, reason_when_missing
from app.core.vocabulary import (
    AmountType,
    BenefitType,
    Category,
    Checker,
    Claimant,
    Currency,
    Frequency,
    Jurisdiction,
    PaidTo,
    PublicationStatus,
    RelationType,
    VerificationStatus,
    YearBasis,
)


class Scheme(Base):
    """What never changes from year to year."""

    __tablename__ = "schemes"
    __table_args__ = (
        one_of("category", Category),
        one_of("benefit_type", BenefitType),
        one_of("jurisdiction", Jurisdiction),
        one_of("year_basis", YearBasis),
    )

    id: Mapped[str] = mapped_column(primary_key=True)
    organisation_id: Mapped[str] = mapped_column(ForeignKey("organisations.id"))
    name: Mapped[str]
    description: Mapped[str]
    category: Mapped[str]
    benefit_type: Mapped[str]
    discretionary: Mapped[bool]
    repayable: Mapped[bool | None]
    jurisdiction: Mapped[str]
    year_basis: Mapped[str]
    official_url: Mapped[str]


class SchemeVersion(MissingValues, Base):
    """One scheme in one year. Rules, amounts, dates and evidence all attach here."""

    __tablename__ = "scheme_versions"
    __table_args__ = (
        UniqueConstraint("scheme_id", "year"),
        CheckConstraint(r"year ~ '^\d{4}(-\d{2})?$'", name="year_format"),
        CheckConstraint("valid_from <= valid_to", name="valid_in_order"),
        one_of("verification_status", VerificationStatus),
        one_of("publication_status", PublicationStatus),
        one_of("verified_by", Checker),
        one_of("recorded_by", Checker),
        CheckConstraint(
            "publication_status = 'unpublished' OR verification_status = 'verified'",
            name="published_is_verified",
        ),
        CheckConstraint(
            "(verification_status = 'verified') = (verified_on IS NOT NULL)", name="verified_date"
        ),
        CheckConstraint(
            "(verification_status = 'verified') = (verified_by IS NOT NULL)", name="verified_who"
        ),
        # ADR 0006: Claude can write down the owner's decision only with the owner's words.
        CheckConstraint(
            "verified_by IS DISTINCT FROM 'owner' OR recorded_by IS NOT NULL",
            name="owner_decision_recorded",
        ),
        CheckConstraint(
            "recorded_by IS DISTINCT FROM 'claude' OR owner_confirmation IS NOT NULL",
            name="owner_words_kept",
        ),
        CheckConstraint(
            "(publication_status = 'unpublished') = (published_on IS NULL)", name="published_date"
        ),
        *reason_when_missing(
            "valid_from",
            "valid_to",
            "application_method",
            "required_documents",
            also=("amounts",),
        ),
        # No amount_schedule rows: a reason in missing_values, and a sentence for the student.
        CheckConstraint(
            "(amounts_note IS NOT NULL) = (missing_values ? 'amounts')", name="amounts_reason"
        ),
        Index(
            "ix_scheme_versions_published",
            "scheme_id",
            postgresql_where=text("publication_status = 'published'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    scheme_id: Mapped[str] = mapped_column(ForeignKey("schemes.id", ondelete="CASCADE"))
    year: Mapped[str]
    valid_from: Mapped[date | None]
    valid_to: Mapped[date | None]
    application_method: Mapped[str | None]
    application_url: Mapped[str]
    required_documents: Mapped[str | None]
    # Optional advice. NULL means there's nothing to say, so these need no reason.
    closes_rule: Mapped[str | None]
    late_applications: Mapped[str | None]
    apply_early_note: Mapped[str | None]
    other_funding_note: Mapped[str | None]
    amounts_note: Mapped[str | None]
    verification_status: Mapped[str]
    publication_status: Mapped[str]
    verified_on: Mapped[date | None]
    verified_by: Mapped[str | None]
    recorded_by: Mapped[str | None]
    owner_confirmation: Mapped[str | None]
    published_on: Mapped[date | None]


def version_key(*, primary: bool) -> Mapped[int]:
    """The link from a child table to its version. Deleting the version deletes its rows."""
    return mapped_column(
        ForeignKey("scheme_versions.id", ondelete="CASCADE"), primary_key=primary, nullable=False
    )


class ApplicationWindow(MissingValues, Base):
    """When one group of applicants can apply. "Open" is worked out from the dates, never stored."""

    __tablename__ = "application_windows"
    __table_args__ = (
        CheckConstraint("opens_on <= closes_on", name="dates_in_order"),
        *reason_when_missing("opens_on", "closes_on"),
    )

    scheme_version_id: Mapped[int] = version_key(primary=True)
    applies_to: Mapped[str] = mapped_column(primary_key=True)
    opens_on: Mapped[date | None]
    closes_on: Mapped[date | None]


class AmountSchedule(Base):
    """One amount for one period. A rate that changes mid-year is two rows."""

    __tablename__ = "amount_schedule"
    __table_args__ = (
        CheckConstraint("amount >= 0", name="amount_not_negative"),
        CheckConstraint("effective_from <= effective_to", name="dates_in_order"),
        one_of("amount_type", AmountType),
        one_of("currency", Currency),
        one_of("benefit_type", BenefitType),
        one_of("paid_to", PaidTo),
        one_of("frequency", Frequency),
        # Same version, same component, dates that overlap: refused. '[]' counts both end days.
        ExcludeConstraint(
            ("scheme_version_id", "="),
            ("component", "="),
            (text("daterange(effective_from, effective_to, '[]')"), "&&"),
            name="ex_amount_schedule_no_overlap",
            using="gist",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    scheme_version_id: Mapped[int] = version_key(primary=False)
    component: Mapped[str]
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    amount_type: Mapped[str]
    currency: Mapped[str]
    benefit_type: Mapped[str]
    paid_to: Mapped[str]
    frequency: Mapped[str]
    calculation_note: Mapped[str | None]
    effective_from: Mapped[date]
    effective_to: Mapped[date]


class EligibilityRule(Base):
    """One rule tree per claimant. Pydantic checks what's inside before it's loaded (Day 11)."""

    __tablename__ = "eligibility_rules"
    __table_args__ = (
        one_of("claimant", Claimant),
        CheckConstraint("jsonb_typeof(rule_definition) = 'object'", name="rule_is_an_object"),
    )

    scheme_version_id: Mapped[int] = version_key(primary=True)
    claimant: Mapped[str] = mapped_column(primary_key=True)
    rule_schema_version: Mapped[int] = mapped_column(SmallInteger)
    rule_definition: Mapped[dict[str, Any]] = mapped_column(JSONB)


class SchemeRelationship(Base):
    """A note such as "you can't have both", shown on the card. The engine doesn't use it."""

    __tablename__ = "scheme_relationships"
    __table_args__ = (
        one_of("relation_type", RelationType),
        CheckConstraint("scheme_id <> related_scheme_id", name="two_different_schemes"),
    )

    scheme_id: Mapped[str] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), primary_key=True
    )
    related_scheme_id: Mapped[str] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), primary_key=True
    )
    relation_type: Mapped[str] = mapped_column(primary_key=True)
    note: Mapped[str]
