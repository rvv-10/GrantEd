"""Tables: sources, source_checks, evidence (docs/database.md)."""

from datetime import date

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Identity, SmallInteger
from sqlalchemy import UniqueConstraint as Unique
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, MissingValues, one_of, reason_when_missing
from app.core.vocabulary import Basis, CheckChange, Checker, WiderJurisdiction


class Source(MissingValues, Base):
    __tablename__ = "sources"
    __table_args__ = (
        CheckConstraint("tier BETWEEN 1 AND 3", name="tier_allowed"),
        one_of("jurisdiction", WiderJurisdiction),
        *reason_when_missing("publication_date"),
        # Checked at commit, so the loader can give a page a new id in one transaction.
        Unique("url", deferrable=True, initially="DEFERRED"),
    )

    id: Mapped[str] = mapped_column(primary_key=True)
    organisation_id: Mapped[str] = mapped_column(ForeignKey("organisations.id"))
    title: Mapped[str]
    url: Mapped[str]
    tier: Mapped[int] = mapped_column(SmallInteger)
    jurisdiction: Mapped[str]
    source_type: Mapped[str]
    publication_date: Mapped[date | None]


class SourceCheck(Base):
    """Who read a source and when. The change history is worked out from these rows (ADR 0007)."""

    __tablename__ = "source_checks"
    __table_args__ = (
        one_of("checked_by", Checker),
        one_of("change", CheckChange),
        CheckConstraint(
            "checked_by = 'owner' OR content_hash IS NOT NULL", name="claude_needs_hash"
        ),
    )

    source_id: Mapped[str] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"), primary_key=True
    )
    checked_on: Mapped[date] = mapped_column(primary_key=True)
    checked_by: Mapped[str] = mapped_column(primary_key=True)
    via: Mapped[str | None]
    content_hash: Mapped[str | None]
    change: Mapped[str | None]


class Evidence(Base):
    """One row per quoted fact. No version means the fact is about the scheme itself."""

    __tablename__ = "evidence"
    __table_args__ = (
        one_of("basis", Basis),
        # Two facts about the scheme itself both have a NULL version, and must still clash.
        Unique(
            "scheme_id",
            "scheme_version_id",
            "fact_key",
            "source_id",
            "locator",
            name="uq_evidence_fact",
            postgresql_nulls_not_distinct=True,
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    scheme_id: Mapped[str] = mapped_column(ForeignKey("schemes.id", ondelete="CASCADE"))
    scheme_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("scheme_versions.id", ondelete="CASCADE"), index=True
    )
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), index=True)
    fact_key: Mapped[str]
    basis: Mapped[str]
    locator: Mapped[str]
    quote: Mapped[str]
