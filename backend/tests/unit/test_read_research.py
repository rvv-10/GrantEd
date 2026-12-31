"""Turning YAML into rows loses nothing. No database needed."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
import yaml

from scripts.load_research import Research, as_json, quoted_facts, read_research, with_reasons
from scripts.validate_research import files_by_year, in_use

RESEARCH = Path(__file__).resolve().parents[3] / "research"
# Every field the loader either stores or leaves in Git on purpose. A new one fails the test below
# until someone decides which it is.
KNOWN_FIELDS = {
    "scheme": {
        *("id", "name", "organisation", "description", "category", "benefit_type"),
        *("discretionary", "repayable", "jurisdiction", "year_basis", "official_url"),
        *("relationships", "description_source", "repayable_source"),
        "claimants",  # not stored: the rule trees say the same, and the validator compares them
    },
    "version": {
        *("scheme", "academic_year", "tax_year", "valid_from", "valid_to", "valid_source"),
        *("verification_status", "verification", "publication_status", "publication"),
        *("application", "amounts", "amounts_note", "amounts_source", "rules"),
        "change_summary",  # Git only: what a correction changed, and why
        *("questions", "sources"),  # Git only: the review trail, and a list evidence repeats
    },
    "application": {
        *("windows", "method", "url", "required_documents", "closes_rule", "late_applications"),
        *("apply_early_note", "other_funding_note", "opens_source", "method_source"),
        *("required_documents_source", "closes_rule_source", "late_applications_source"),
        *("apply_early_note_source", "other_funding_note_source"),
    },
}


@pytest.fixture(scope="module")
def research() -> Research:
    return read_research(RESEARCH)


def test_every_quote_in_the_records_becomes_evidence(research: Research) -> None:
    quotes = 0
    for folder in (RESEARCH / "schemes").glob("*/"):
        files = [(folder / "scheme.yaml", {})]
        for year in files_by_year(folder).values():
            files += [(path, record) for path, record in year if record is in_use(year)]
        quotes += sum(path.read_text(encoding="utf-8").count(" quote: ") for path, _ in files)
    assert len(research.rows["evidence"]) == quotes


def test_every_field_in_the_records_is_accounted_for() -> None:
    for path in (RESEARCH / "schemes").glob("*/*.yaml"):
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        kind = "scheme" if path.name == "scheme.yaml" else "version"
        assert set(record) <= KNOWN_FIELDS[kind], path
        assert set(record.get("application", {})) <= KNOWN_FIELDS["application"], path


def test_facts_are_named_by_what_they_support() -> None:
    fact = {"quote": "q"}
    record = {
        "valid_source": fact,
        "application": {"method_source": fact, "windows": [{"applies_to": "Everyone", **fact}]},
        "amounts": [
            {"component": "grant", "effective_from": date(2026, 9, 1), "paid_to_source": fact}
        ],
        "rules": [
            {"rule": {"all": [{"not": {"condition": {"id": "young", "increase": fact, **fact}}}]}}
        ],
    }
    assert [key for key, _ in quoted_facts(record)] == [
        "valid",
        "application.method",
        "window.Everyone",
        "amount.grant.2026-09-01.paid_to",
        "rule.young",
        "rule.young.increase",
    ]


def test_dates_borrowed_from_another_provider_are_an_interpretation(research: Research) -> None:
    borrowed = {
        row["scheme_id"]
        for row in research.rows["evidence"]
        if row["fact_key"] == "valid" and row["basis"] == "interpretation"
    }
    assert "SCH-ROI-UCD-CNF" in borrowed and "SCH-ROI-SUSI-FEE" not in borrowed


def test_a_marker_becomes_null_with_its_reason() -> None:
    assert with_reasons(opens_on="not_stated", closes_on=date(2026, 1, 1)) == {
        "opens_on": None,
        "closes_on": date(2026, 1, 1),
        "missing_values": {"opens_on": "not_stated"},
    }


def test_amounts_keep_their_exact_cents(research: Research) -> None:
    amounts = [row["amount"] for row in research.rows["amount_schedule"]]
    assert Decimal("1818.44") in amounts


def test_a_date_in_a_rule_becomes_text() -> None:
    assert as_json({"value": date(2026, 9, 1)}) == {"value": "2026-09-01"}
