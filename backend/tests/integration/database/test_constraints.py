"""PostgreSQL refuses bad research data, whoever sends it. The first 11 were tried on Day 5."""

from datetime import date
from typing import Any

import pytest
from sqlalchemy import Connection, insert, select, update
from sqlalchemy.exc import IntegrityError

from app.institutions.models import Institution, Organisation, SchemeInstitution
from app.schemes.models import (
    AmountSchedule,
    ApplicationWindow,
    EligibilityRule,
    Scheme,
    SchemeRelationship,
    SchemeVersion,
)
from app.sources.models import Evidence, Source, SourceCheck

SCHEME = {
    "organisation_id": "ORG-A",
    "name": "Example",
    "description": "An example scheme.",
    "category": "bursary",
    "benefit_type": "grant",
    "discretionary": False,
    "jurisdiction": "ROI",
    "year_basis": "tax_year",
    "official_url": "https://example.test/",
}
VERSION = {
    "scheme_id": "SCH-ROI-A",
    "year": "2026",
    "valid_from": date(2026, 1, 1),
    "valid_to": date(2026, 12, 31),
    "application_method": "Online",
    "application_url": "https://example.test/apply",
    "required_documents": "None",
    "verification_status": "researching",
    "publication_status": "unpublished",
}
AMOUNT = {
    "component": "grant",
    "amount": 100,
    "amount_type": "exact",
    "currency": "EUR",
    "benefit_type": "grant",
    "paid_to": "student",
    "frequency": "per_tax_year",
    "effective_from": date(2026, 1, 1),
    "effective_to": date(2026, 6, 30),
}
FACT = {
    "scheme_id": "SCH-ROI-A",
    "source_id": "SRC-A",
    "fact_key": "description",
    "basis": "official",
    "locator": "Top",
    "quote": "An example.",
}
VERIFIED = {
    "verification_status": "verified",
    "verified_on": date(2026, 12, 25),
    "verified_by": "claude",
}


@pytest.fixture
def version(db: Connection) -> int:
    """One valid example of everything the tests build on. Returns the version's id."""
    db.execute(
        insert(Organisation),
        {"id": "ORG-A", "name": "A", "org_type": "university", "jurisdiction": "ROI"},
    )
    db.execute(insert(Scheme), [{"id": "SCH-ROI-A", **SCHEME}, {"id": "SCH-ROI-B", **SCHEME}])
    db.execute(
        insert(Source),
        {
            "id": "SRC-A",
            "organisation_id": "ORG-A",
            "title": "A page",
            "url": "https://example.test/page",
            "tier": 1,
            "jurisdiction": "ROI",
            "source_type": "webpage",
            "missing_values": {"publication_date": "not_stated"},
        },
    )
    db.execute(
        insert(Institution),
        {
            "id": "INST-ROI-A",
            "organisation_id": "ORG-A",
            "jurisdiction": "ROI",
            "provider_type": "university",
            "publicly_funded": True,
            "official_website": "https://example.test/",
            "money_page": "https://example.test/money",
        },
    )
    version_id = db.scalar(insert(SchemeVersion).values(VERSION).returning(SchemeVersion.id))
    assert version_id is not None
    db.execute(insert(AmountSchedule).values(scheme_version_id=version_id, **AMOUNT))
    db.execute(
        insert(EligibilityRule).values(
            scheme_version_id=version_id,
            claimant="student",
            rule_schema_version=1,
            rule_definition={"all": []},
        )
    )
    db.execute(insert(Evidence).values(FACT))
    return version_id


def refused(db: Connection, statement: Any, constraint: str) -> None:
    """The statement fails, and on the constraint we meant."""
    with pytest.raises(IntegrityError) as caught:
        db.execute(statement)
    assert caught.value.orig.diag.constraint_name == constraint


def test_one_version_per_scheme_and_year(db: Connection, version: int) -> None:
    refused(db, insert(SchemeVersion).values(VERSION), "uq_scheme_versions_scheme_id_year")


@pytest.mark.parametrize(
    ("changes", "constraint"),
    [
        ({"valid_from": None}, "valid_from_reason"),
        ({"missing_values": {"valid_from": "not_stated"}}, "valid_from_reason"),
        (
            {"publication_status": "published", "published_on": date(2026, 12, 25)},
            "published_is_verified",
        ),
        ({**VERIFIED, "verified_on": None}, "verified_date"),
        ({**VERIFIED, "verified_by": None}, "verified_who"),
        ({**VERIFIED, "verified_by": "owner"}, "owner_decision_recorded"),
        ({**VERIFIED, "verified_by": "owner", "recorded_by": "claude"}, "owner_words_kept"),
        ({**VERIFIED, "publication_status": "published"}, "published_date"),
        ({"missing_values": {"amounts": "not_stated"}}, "amounts_reason"),
        ({"missing_values": {"valid_form": "not_stated"}}, "missing_values_columns"),
        (
            {"valid_from": None, "missing_values": {"valid_from": "dunno"}},
            "missing_values_reasons",
        ),
        ({"valid_to": date(2025, 1, 1)}, "valid_in_order"),
        ({"year": "2026/27"}, "year_format"),
        ({"verification_status": "done"}, "verification_status_allowed"),
    ],
)
def test_a_version_must_make_sense(
    db: Connection, version: int, changes: dict, constraint: str
) -> None:
    statement = update(SchemeVersion).where(SchemeVersion.id == version).values(changes)
    refused(db, statement, f"ck_scheme_versions_{constraint}")


@pytest.mark.parametrize(
    "changes",
    [
        VERIFIED,
        {**VERIFIED, "publication_status": "published", "published_on": date(2027, 1, 20)},
        {
            **VERIFIED,
            "verified_by": "owner",
            "recorded_by": "claude",
            "owner_confirmation": "I've verified it.",
        },
        {"valid_to": None, "missing_values": {"valid_to": "not_stated"}},
        {"amounts_note": "Paid to the college.", "missing_values": {"amounts": "not_stated"}},
    ],
)
def test_a_sensible_version_is_accepted(db: Connection, version: int, changes: dict) -> None:
    db.execute(update(SchemeVersion).where(SchemeVersion.id == version).values(changes))


def test_amounts_for_one_component_cannot_overlap(db: Connection, version: int) -> None:
    """30 June is in both periods, so even one shared day is refused."""
    later = {**AMOUNT, "effective_from": date(2026, 6, 30), "effective_to": date(2026, 12, 31)}
    statement = insert(AmountSchedule).values(scheme_version_id=version, **later)
    refused(db, statement, "ex_amount_schedule_no_overlap")


def test_a_rate_can_change_mid_year(db: Connection, version: int) -> None:
    later = {**AMOUNT, "effective_from": date(2026, 7, 1), "effective_to": date(2026, 12, 31)}
    other = {**AMOUNT, "component": "extra grant"}
    for amount in (later, other):
        db.execute(insert(AmountSchedule).values(scheme_version_id=version, **amount))


def test_one_rule_tree_per_claimant(db: Connection, version: int) -> None:
    statement = insert(EligibilityRule).values(
        scheme_version_id=version,
        claimant="student",
        rule_schema_version=1,
        rule_definition={"any": []},
    )
    refused(db, statement, "pk_eligibility_rules")


def test_evidence_needs_a_known_source(db: Connection, version: int) -> None:
    statement = insert(Evidence).values({**FACT, "source_id": "SRC-NOPE"})
    refused(db, statement, "fk_evidence_source_id")


def test_the_same_scheme_fact_cannot_be_stored_twice(db: Connection, version: int) -> None:
    """Both rows have a NULL version. A plain UNIQUE would let them through."""
    refused(db, insert(Evidence).values(FACT), "uq_evidence_fact")


def test_a_source_in_use_cannot_be_deleted(db: Connection, version: int) -> None:
    refused(db, Source.__table__.delete(), "fk_evidence_source_id")


def test_taking_part_needs_a_source(db: Connection, version: int) -> None:
    link = {"scheme_id": "SCH-ROI-A", "institution_id": "INST-ROI-A"}
    refused(
        db,
        insert(SchemeInstitution).values(**link, participates="yes"),
        "ck_scheme_institutions_answer_needs_source",
    )


def test_a_relationship_needs_two_recorded_schemes(db: Connection, version: int) -> None:
    statement = insert(SchemeRelationship).values(
        scheme_id="SCH-ROI-A",
        related_scheme_id="SCH-ROI-NOPE",
        relation_type="excludes_if_eligible",
        note="You can't have both.",
    )
    refused(db, statement, "fk_scheme_relationships_related_scheme_id")


def test_a_window_cannot_close_before_it_opens(db: Connection, version: int) -> None:
    statement = insert(ApplicationWindow).values(
        scheme_version_id=version,
        applies_to="Everyone",
        opens_on=date(2026, 2, 1),
        closes_on=date(2026, 1, 1),
    )
    refused(db, statement, "ck_application_windows_dates_in_order")


def test_claudes_check_needs_a_hash(db: Connection, version: int) -> None:
    check = {"source_id": "SRC-A", "checked_on": date(2026, 12, 25)}
    db.execute(insert(SourceCheck).values(**check, checked_by="owner"))
    statement = insert(SourceCheck).values(**check, checked_by="claude")
    refused(db, statement, "ck_source_checks_claude_needs_hash")


def test_deleting_a_version_deletes_what_belongs_to_it(db: Connection, version: int) -> None:
    db.execute(SchemeVersion.__table__.delete())
    assert db.scalars(select(AmountSchedule.id)).all() == []
    assert db.scalars(select(EligibilityRule.claimant)).all() == []
    assert len(db.scalars(select(Evidence.id)).all()) == 1  # a fact about the scheme itself stays
