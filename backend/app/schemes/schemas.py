"""How a scheme looks to the website."""

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

from app.core.vocabulary import (
    AmountType,
    BenefitType,
    Category,
    Claimant,
    Currency,
    Frequency,
    Jurisdiction,
    MissingReason,
    PaidTo,
    RelationType,
    YearBasis,
)
from app.sources.schemas import CheckedSource, Fact, Quoted


class SchemeSummary(BaseModel):
    id: str
    name: str
    description: str
    provider: str
    jurisdiction: Jurisdiction = Field(
        description="Where the provider is. The rules say who can apply, and it can be wider"
    )
    category: Category
    benefit_type: BenefitType
    discretionary: bool = Field(description="Places or funds are limited, so the provider decides")
    repayable: bool | None
    years: list[str] = Field(description="The year the questions ask about comes first")
    published: bool = Field(description="False only in a preview")


class WindowStatus(StrEnum):
    NOT_OPEN_YET = "not_open_yet"
    OPEN = "open"
    CLOSED = "closed"
    NO_DATES = "no_dates"  # dates don't apply: nobody has to apply, for example
    CHECK = "check"  # the official pages don't give enough to say


class Window(BaseModel):
    applies_to: str
    status: WindowStatus = Field(description="Worked out from the dates on the day you ask")
    opens_on: date | None
    closes_on: date | None = Field(description="The last day to apply")
    missing: dict[str, MissingReason] = Field(description="Why a date is null")


class MayFit(BaseModel):
    """Who the rules don't rule out, going by this one answer. It isn't a yes."""

    college: list[Literal["dcu", "maynooth", "qub", "tcd", "tudublin", "ucd", "other"]]
    study_level: list[Literal["undergraduate", "postgraduate"]]


class Amount(BaseModel):
    component: str
    amount: Decimal = Field(description="Sent as text, so no cent is lost")
    amount_type: AmountType
    currency: Currency
    benefit_type: BenefitType
    paid_to: PaidTo
    frequency: Frequency
    calculation_note: str | None
    effective_from: date
    effective_to: date


class ListedScheme(SchemeSummary):
    windows: list[Window] = Field(description="Of every year listed")
    may_fit: MayFit
    amounts: list[Amount] = Field(description="Of the newest year")
    amounts_note: str | None = Field(description="Why no amounts are listed")


class Note(Quoted):
    text: str


class Requirement(Quoted):
    """One thing the rules ask for. A `check` or `exception` is for someone else to decide."""

    id: str
    kind: Literal["condition", "check", "exception"]
    plain_english: str
    note: Note | None = Field(description="Something more to know, such as who isn't covered")


class RuleGroup(BaseModel):
    """`all`: every item. `any`: at least one. `not`: the one item must not hold."""

    kind: Literal["all", "any", "not"]
    items: list["RuleGroup | Requirement"]


class Rule(BaseModel):
    claimant: Claimant
    rule: RuleGroup | Requirement


class Version(BaseModel):
    """One year of a scheme."""

    year: str
    valid_from: date | None
    valid_to: date | None
    application_method: str | None
    application_url: str
    required_documents: str | None
    closes_rule: str | None
    late_applications: str | None
    apply_early_note: str | None
    other_funding_note: str | None
    windows: list[Window]
    amounts: list[Amount]
    amounts_note: str | None = Field(description="Why no amounts are listed")
    missing: dict[str, MissingReason] = Field(description="Why a value above is null or empty")
    rules: list[Rule]
    facts: list[Fact] = Field(
        description="Every other quote: for the values above, and for part of a rule"
    )
    verified_on: date
    published: bool = Field(description="False only in a preview")


class Relationship(Quoted):
    """Whether two schemes can be combined. Shown as a note: the rules don't use it."""

    relation_type: RelationType
    note: str
    related_scheme_id: str | None = Field(description="null if that scheme isn't published")
    related_scheme_name: str | None


class SchemeDetail(SchemeSummary):
    year_basis: YearBasis
    official_url: str
    relationships: list[Relationship]
    versions: list[Version] = Field(description="The year the questions ask about comes first")
    sources: list[CheckedSource]
