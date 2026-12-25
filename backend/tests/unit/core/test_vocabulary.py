"""The database and the research validator allow the same words. Day 14 makes them one list."""

from app.core import vocabulary as v
from scripts import validate_research as validator


def test_both_lists_agree() -> None:
    pairs = [
        (v.MissingReason, validator.MARKERS),
        (v.VerificationStatus, validator.VERIFICATION),
        (v.PublicationStatus, validator.PUBLICATION),
        (v.Basis, validator.BASIS),
        (v.Checker, validator.CHECKERS),
        (v.Jurisdiction, validator.JURISDICTIONS),
        (v.OrgType, validator.ORG_TYPES),
        (v.Category, validator.CATEGORIES),
        (v.BenefitType, validator.BENEFIT_TYPES),
        (v.RelationType, validator.RELATION_TYPES),
        (v.CheckChange, validator.CHANGES),
        (v.Currency, validator.AMOUNT_ENUMS["currency"]),
        (v.AmountType, validator.AMOUNT_ENUMS["amount_type"]),
        (v.PaidTo, validator.AMOUNT_ENUMS["paid_to"]),
        (v.Frequency, validator.AMOUNT_ENUMS["frequency"]),
    ]
    for ours, theirs in pairs:
        assert {str(value) for value in ours} == theirs, ours.__name__
