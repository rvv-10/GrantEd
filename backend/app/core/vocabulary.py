"""The fixed lists in docs/database.md: one spelling each, checked by the database too."""

from enum import StrEnum


class Jurisdiction(StrEnum):
    """Where a scheme or college is. Organisations and sources may also be UK-wide."""

    ROI = "ROI"
    NI = "NI"


class WiderJurisdiction(StrEnum):
    ROI = "ROI"
    NI = "NI"
    UK = "UK"


class OrgType(StrEnum):
    GOVERNMENT_DEPARTMENT = "government_department"
    GOVERNMENT_BODY = "government_body"
    REGULATOR = "regulator"
    UNIVERSITY = "university"
    CHARITY = "charity"
    MEDIA = "media"


class Category(StrEnum):
    GOVERNMENT_GRANT = "government_grant"
    GOVERNMENT_LOAN = "government_loan"
    TAX_RELIEF = "tax_relief"
    HARDSHIP = "hardship"
    BURSARY = "bursary"
    SCHOLARSHIP = "scholarship"
    DISABILITY = "disability"
    ACCOMMODATION = "accommodation"
    CHARITABLE = "charitable"


class BenefitType(StrEnum):
    GRANT = "grant"
    LOAN = "loan"
    SCHOLARSHIP = "scholarship"
    TAX_CREDIT = "tax_credit"
    TAX_RELIEF = "tax_relief"
    FEE_PAYMENT = "fee_payment"
    SERVICE = "service"


class YearBasis(StrEnum):
    ACADEMIC_YEAR = "academic_year"
    TAX_YEAR = "tax_year"


class AmountType(StrEnum):
    EXACT = "exact"
    UP_TO = "up_to"


class Currency(StrEnum):
    EUR = "EUR"
    GBP = "GBP"


class PaidTo(StrEnum):
    STUDENT = "student"
    CLAIMANT = "claimant"
    INSTITUTION = "institution"


class Frequency(StrEnum):
    PER_TAX_YEAR = "per_tax_year"
    PER_ACADEMIC_YEAR = "per_academic_year"
    ONE_OFF = "one_off"  # the whole award, even if it's paid in parts


class Claimant(StrEnum):
    STUDENT = "student"
    PARENT = "parent"


class RelationType(StrEnum):
    EXCLUDES_IF_ELIGIBLE = "excludes_if_eligible"
    STACKS_WITH = "stacks_with"
    COUNTS_AS_INCOME_FOR = "counts_as_income_for"


class VerificationStatus(StrEnum):
    RESEARCHING = "researching"
    AWAITING_VERIFICATION = "awaiting_verification"
    VERIFIED = "verified"


class PublicationStatus(StrEnum):
    UNPUBLISHED = "unpublished"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Checker(StrEnum):
    CLAUDE = "claude"
    OWNER = "owner"


class CheckChange(StrEnum):
    NONE_TO_FACTS = "none_to_facts"
    FACTS_CHANGED = "facts_changed"
    UNDER_REVIEW = "under_review"


class Basis(StrEnum):
    OFFICIAL = "official"
    INTERPRETATION = "interpretation"


class Participation(StrEnum):
    YES = "yes"
    NO = "no"
    UNKNOWN = "unknown"


class MissingReason(StrEnum):
    """Why a value is NULL (ADR 0004)."""

    NOT_RESEARCHED = "not_researched"
    UNKNOWN = "unknown"
    NOT_STATED = "not_stated"
    NOT_APPLICABLE = "not_applicable"
