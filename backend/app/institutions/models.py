"""Tables: organisations, institutions, scheme_institutions (docs/database.md)."""

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, MissingValues, one_of, reason_when_missing
from app.core.vocabulary import Jurisdiction, OrgType, Participation, WiderJurisdiction


class Organisation(Base):
    """Runs a scheme, publishes a source or is a college. A name is written once."""

    __tablename__ = "organisations"
    __table_args__ = (
        one_of("org_type", OrgType),
        one_of("jurisdiction", WiderJurisdiction),
        # Checked at commit, so the loader can give an organisation a new id in one transaction.
        UniqueConstraint("name", deferrable=True, initially="DEFERRED"),
    )

    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    org_type: Mapped[str]
    jurisdiction: Mapped[str]


class Institution(MissingValues, Base):
    __tablename__ = "institutions"
    __table_args__ = (
        one_of("jurisdiction", Jurisdiction),
        *reason_when_missing("publicly_funded", "official_website", "money_page"),
        UniqueConstraint("organisation_id", deferrable=True, initially="DEFERRED"),
    )

    id: Mapped[str] = mapped_column(primary_key=True)
    organisation_id: Mapped[str] = mapped_column(ForeignKey("organisations.id"))
    jurisdiction: Mapped[str]
    provider_type: Mapped[str]
    publicly_funded: Mapped[bool | None]
    official_website: Mapped[str | None]
    money_page: Mapped[str | None]  # where the college tells its students about money


class SchemeInstitution(Base):
    """Does this college take part in this scheme? A yes or no needs a source."""

    __tablename__ = "scheme_institutions"
    __table_args__ = (
        one_of("participates", Participation),
        CheckConstraint(
            "participates = 'unknown' OR "
            "(source_id IS NOT NULL AND locator IS NOT NULL AND quote IS NOT NULL)",
            name="answer_needs_source",
        ),
    )

    scheme_id: Mapped[str] = mapped_column(
        ForeignKey("schemes.id", ondelete="CASCADE"), primary_key=True
    )
    institution_id: Mapped[str] = mapped_column(
        ForeignKey("institutions.id", ondelete="CASCADE"), primary_key=True
    )
    participates: Mapped[str]
    source_id: Mapped[str | None] = mapped_column(ForeignKey("sources.id"))
    locator: Mapped[str | None]
    quote: Mapped[str | None]
