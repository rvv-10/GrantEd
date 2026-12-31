"""The research validator: the real files pass, and each kind of mistake is caught."""

import json
import re
import shutil
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pytest
import yaml

from scripts import validate_research as validator

REPO = Path(__file__).resolve().parents[3]
RTC = "research/schemes/sch-roi-rtc/2026.yaml"
SCL = "research/schemes/sch-ni-scl/2026-27.yaml"
SCL_SCHEME = "research/schemes/sch-ni-scl/scheme.yaml"
RTC_SCHEME = "research/schemes/sch-roi-rtc/scheme.yaml"
EXCEL = "research/schemes/sch-roi-dcu-excel/2026-27.yaml"
CNF = "research/schemes/sch-roi-ucd-cnf/2026-27.yaml"
SOURCES = "research/sources.yaml"
QUESTIONS = "research/questions.yaml"
INSTITUTIONS = "research/institutions.yaml"
AWARDS = "research/award_screening.yaml"
FIXTURE = REPO / "backend" / "tests" / "fixtures" / "rent_tax_credit_2026.json"

Run = Callable[[], list[str]]


def point_validator_at(monkeypatch: pytest.MonkeyPatch, root: Path) -> None:
    monkeypatch.setattr(validator, "ROOT", root)
    monkeypatch.setattr(validator, "RESEARCH", root / "research")
    monkeypatch.setattr(validator, "errors", [])


@pytest.fixture
def copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A private copy of the research files that a test can break."""
    shutil.copytree(REPO / "research", tmp_path / "research")
    point_validator_at(monkeypatch, tmp_path)
    return tmp_path


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, f"test is out of date: {old!r} isn't in {path.name}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_the_real_research_files_are_valid(monkeypatch: pytest.MonkeyPatch) -> None:
    point_validator_at(monkeypatch, REPO)
    assert validator.main() == 0, validator.errors


OWNER_BLOCK = """verification_status: verified
verification:
  verified_by: {by}
  verified_on: 2026-12-23
  recorded_by: claude
"""

MISTAKES = [
    # blanks and evidence (ADR 0004)
    ("blank value", SOURCES, "    tier: 1\n", "    tier:\n", "blank value"),
    ("unknown source", RTC, "source: SRC-REV-RTC-PPR", "source: SRC-NOPE", "unknown source"),
    ("missing quote", SCL, 'quote: "normally live', 'quoted: "normally live', "missing quote"),
    ("unknown with no question", RTC, "opens: not_stated", "opens: unknown", "link a question"),
    # rules and fields (R5, ADR 0008)
    ("field typo", RTC, "field: rent_payer", "field: rent_payr", "isn't in docs/fields.md"),
    ("value not allowed", SCL, "value: ROI", "value: roi", "isn't an allowed value"),
    ("unknown operator", RTC, "operator: less_than", "operator: eval", "unknown operator"),
    ("removed operator", RTC, "operator: less_than", "operator: missing", "unknown operator"),
    ("order on a word", SCL, "operator: equals", "operator: less_than", "only works on numbers"),
    ("in without a list", SCL, "operator: equals", "operator: in", "needs a list"),
    ("manual with no kind", RTC, "kind: check", "kind: maybe", "kind must be one of"),
    (
        "misspelt key",
        RTC,
        "        plain_english:",
        "        plain_englsh:",
        "missing plain_english",
    ),
    ("two trees per claimant", RTC, "claimant: parent", "claimant: student", "one rule tree"),
    ("note names an id", RTC, "The law also counts", "SCH-ROI-RTC counts", "name the scheme"),
    ("question id on the site", SCL, "to be lower.", "to be lower (Q-009).", "our own ids"),
    # versions, dates and amounts (docs/database.md)
    ("wrong year", RTC, "tax_year: 2026", "tax_year: 2025", "matches the file name"),
    ("closes first", SCL, "closes: 2027-05-31", "closes: 2026-01-01", "end date is before"),
    (
        "automatic, with a date",
        EXCEL,
        "closes: not_applicable",
        "closes: not_stated",
        "go together",
    ),
    ("overlap", RTC, "credit, jointly assessed couple", "credit, single claimant", "overlapping"),
    ("bad category", SCL_SCHEME, "category: government_loan", "category: Loan", "category must be"),
    ("unknown body", SCL_SCHEME, "organisation: ORG-SFNI", "organisation: ORG-X", "unknown org"),
    # links that reach the website
    ("link that runs code", RTC_SCHEME, "https://www.revenue", "javascript:x//", "an https://"),
    ("link without HTTPS", RTC_SCHEME, "https://www.revenue", "http://www.revenue", "an https://"),
    # registers
    ("question not marked", QUESTIONS, "    blocking: true\n", "", "blocking must be true or"),
    ("bad institution id", INSTITUTIONS, "id: INST-NI-QUB", "id: QUB", "id must look like"),
    ("checklist typo", INSTITUTIONS, "access_office:", "acces_office:", "exactly the items"),
    (
        "unclear counted as eligible",
        AWARDS,
        "\n    decision: needs_evidence",
        "\n    decision: include",
        "unclear doesn't count",
    ),
]


@pytest.mark.parametrize(
    ("file", "old", "new", "message"), [m[1:] for m in MISTAKES], ids=[m[0] for m in MISTAKES]
)
def test_a_mistake_is_caught(copy: Path, file: str, old: str, new: str, message: str) -> None:
    replace_once(copy / file, old, new)
    assert validator.main() == 1
    assert any(message in error for error in validator.errors), validator.errors


def set_verification(path: Path, block: str) -> None:
    """Swap the status whatever it is now, so these tests outlive each record's real progress."""
    text = path.read_text(encoding="utf-8")
    pattern = r"^verification_status: .*\n(?:verification:\n(?:  .*\n)+)?"
    text, count = re.subn(pattern, lambda _: block, text, count=1, flags=re.MULTILINE)
    assert count == 1
    path.write_text(text, encoding="utf-8")


CLAUDE_BLOCK = """verification_status: verified
verification:
  verified_by: claude
  verified_on: 2026-12-25
  judgements:
    - about: [second_home_for_course, no_state_housing_support_child]
      decision: Both follow Revenue's wording as closely as the question allows.
"""


def check_every_source_twice(root: Path) -> None:
    """Real sources gain checks over time, so give each one two matching checks."""
    path = root / SOURCES
    register = yaml.safe_load(path.read_text(encoding="utf-8"))
    for source in register["sources"]:
        source["checks"] = [
            {"date": date(2026, 12, day), "by": "claude", "content_hash": "sha256:same"}
            for day in (1, 2)
        ]
    path.write_text(yaml.safe_dump(register, allow_unicode=True), encoding="utf-8")


def test_an_unverified_record_cannot_be_published(copy: Path) -> None:
    set_verification(copy / RTC, "verification_status: awaiting_verification\n")
    replace_once(copy / RTC, "publication_status: unpublished", "publication_status: published")
    assert validator.main() == 1
    assert any("published requires verified" in error for error in validator.errors)


def test_claude_can_verify_a_record_with_its_judgements_written(copy: Path) -> None:
    check_every_source_twice(copy)
    set_verification(copy / RTC, CLAUDE_BLOCK)
    assert validator.main() == 0, validator.errors


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("second_home_for_course, ", "", "'second_home_for_course' needs a judgement"),
        ("      decision: Both", "      reason: Both", "needs about and decision"),
        ("2026-12-25", "today", "verified_on must be a date"),
    ],
)
def test_claude_verification_must_be_complete(copy: Path, old: str, new: str, message: str) -> None:
    set_verification(copy / RTC, CLAUDE_BLOCK.replace(old, new))
    assert validator.main() == 1
    assert any(message in error for error in validator.errors), validator.errors


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"tier": 2}, "isn't tier 1"),
        ({"checks": "under_review"}, "still under_review"),
    ],
)
def test_claude_cannot_verify_on_weak_or_changed_sources(
    copy: Path, change: dict, message: str
) -> None:
    path = copy / SOURCES
    register = yaml.safe_load(path.read_text(encoding="utf-8"))
    source = next(s for s in register["sources"] if s["id"] == "SRC-REV-RTC-PPR")
    if "tier" in change:
        source["tier"] = change["tier"]
    else:
        source["checks"][-1]["change"] = change["checks"]
    path.write_text(yaml.safe_dump(register, allow_unicode=True), encoding="utf-8")
    set_verification(copy / RTC, CLAUDE_BLOCK)
    assert validator.main() == 1
    assert any(message in error for error in validator.errors), validator.errors


def test_verified_needs_blocking_questions_resolved(copy: Path) -> None:
    set_verification(copy / RTC, CLAUDE_BLOCK)
    replace_once(copy / RTC, "questions: []", "questions: [Q-001]")
    path = copy / QUESTIONS
    register = yaml.safe_load(path.read_text(encoding="utf-8"))
    question = next(q for q in register["questions"] if q["id"] == "Q-001")
    question.update(status="open", blocking=True)
    path.write_text(yaml.safe_dump(register, allow_unicode=True), encoding="utf-8")
    assert validator.main() == 1
    assert any("blocking question Q-001" in e for e in validator.errors), validator.errors


def test_only_the_owner_can_publish(copy: Path) -> None:
    set_verification(copy / RTC, CLAUDE_BLOCK)
    published = (
        "publication_status: published\npublication:\n  published_by: claude\n"
        "  published_on: 2026-12-25\n  recorded_by: claude\n"
    )
    replace_once(copy / RTC, "publication_status: unpublished\n", published)
    assert validator.main() == 1
    assert any("published_by must be owner" in e for e in validator.errors), validator.errors


@pytest.mark.parametrize(
    ("by", "message"),
    [("someone", "verified_by must be owner"), ("owner", "copied exactly")],
)
def test_owner_verification_needs_their_words(copy: Path, by: str, message: str) -> None:
    set_verification(copy / RTC, OWNER_BLOCK.format(by=by))
    assert validator.main() == 1
    assert any(message in error for error in validator.errors), validator.errors


def test_awaiting_verification_needs_a_second_check(copy: Path) -> None:
    path = copy / SOURCES
    register = yaml.safe_load(path.read_text(encoding="utf-8"))
    for source in register["sources"]:
        source["checks"] = source["checks"][:1]
    path.write_text(yaml.safe_dump(register, allow_unicode=True), encoding="utf-8")
    set_verification(copy / SCL, "verification_status: awaiting_verification\n")
    assert validator.main() == 1
    assert any("second check" in error for error in validator.errors), validator.errors


def test_publishing_needs_the_related_scheme_recorded(copy: Path) -> None:
    """ADR 0007: a student must never see one scheme without the other it warns about."""
    replace_once(
        copy / SCL_SCHEME,
        "related_scheme: SCH-ROI-SUSI-FEE",
        "related_scheme: SCH-ROI-SUSI-PT",  # in the inventory, but only discovered
    )
    replace_once(copy / SCL, "publication_status: unpublished", "publication_status: published")
    assert validator.main() == 1
    assert any("has no record" in error for error in validator.errors), validator.errors


def test_a_changed_page_must_be_explained(copy: Path) -> None:
    """ADR 0007: a second check with a different hash needs `change`."""
    second = "      - date: 2030-01-01\n        by: claude\n        content_hash: sha256:new\n"
    path = copy / SOURCES
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    line = next(x for x in lines if x.startswith("        content_hash: sha256:"))
    replace_once(path, line, line + second)
    assert validator.main() == 1
    assert any("the hash changed" in error for error in validator.errors)


def test_rent_tax_credit_fixture_follows_the_rule_format(monkeypatch: pytest.MonkeyPatch) -> None:
    """The engine's worked example uses the same node shapes and fields as real records."""
    point_validator_at(monkeypatch, REPO)
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    source_ids = set(validator.check_sources(validator.check_organisations()))
    ids: list[str] = []
    for entry in fixture["rules"]:
        ids += validator.check_rule(entry["claimant"], entry["rule"], source_ids)
    assert validator.errors == []
    assert [entry["claimant"] for entry in fixture["rules"]] == ["student", "parent"]
    assert len(ids) == len(set(ids)) == 26


INCOME_LIMIT = {
    "id": "income_under_limit",
    "plain_english": "Your household income is under the limit.",
    "field": "household_income_eur",
    "operator": "less_than",
    "value": 120000,
    "basis": "official",
    "source": "SRC-SUSI-THRESH",
    "locator": "table",
    "quote": "Reckonable income must be under €120,000",
    "increase": {
        "amount": 4950,
        "for_each": "other_household_students",
        "source": "SRC-SUSI-THRESH",
        "locator": "table",
        "quote": "+€4,950",
    },
}


def income_errors(monkeypatch: pytest.MonkeyPatch, **changes: object) -> list[str]:
    point_validator_at(monkeypatch, REPO)
    node = {"condition": {**INCOME_LIMIT, **changes}}
    validator.check_rule("test", node, {"SRC-SUSI-THRESH"})
    return validator.errors


def test_an_income_limit_that_grows_with_the_household_is_valid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert income_errors(monkeypatch) == []


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"operator": "equals"}, "can't use equals"),
        ({"value": "120000"}, "needs a whole number"),
        ({"operator": "greater_than"}, "only works on an upper limit"),
        ({"field": "dependent_children"}, "only works on an upper limit"),
        ({"increase": 4950}, "must have amount, for_each"),
        ({"increase": {**INCOME_LIMIT["increase"], "amount": 0}}, "above 0"),
        ({"increase": {**INCOME_LIMIT["increase"], "for_each": "study_mode"}}, "whole-number"),
        ({"increase": {**INCOME_LIMIT["increase"], "quote": ""}}, "missing quote"),
    ],
)
def test_a_broken_income_limit_is_caught(
    monkeypatch: pytest.MonkeyPatch, changes: dict, message: str
) -> None:
    errors = income_errors(monkeypatch, **changes)
    assert any(message in error for error in errors), errors


def test_a_version_without_amounts_must_say_why(copy: Path) -> None:
    path = copy / SCL
    text = path.read_text(encoding="utf-8")
    start, end = text.index("amounts:\n"), text.index("rules:\n")
    path.write_text(text[:start] + "amounts: not_stated\n\n" + text[end:], encoding="utf-8")
    assert validator.main() == 1
    assert any("needs an amounts_note" in error for error in validator.errors), validator.errors


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("about: [valid dates]", "about: [something else]", "'valid dates' needs a judgement"),
        ("about: [valid dates]", "about: [valid dates, 1,818.44]", "about entry must be text"),
        ("claimant: student", "claimant: parent", "claimants in scheme.yaml"),
    ],
)
def test_a_mislabelled_fact_is_caught(copy: Path, old: str, new: str, message: str) -> None:
    replace_once(copy / CNF, old, new)
    assert validator.main() == 1
    assert any(message in error for error in validator.errors), validator.errors


OWNERS_WORDS = """publication_status: {status}
publication:
  published_by: owner
  published_on: 2027-01-20
  recorded_by: claude
  owner_confirmation: Made up for this test.
"""


def add_correction(root: Path, first: str, second: str, summary: str, name: str = "2") -> None:
    """Give one record a second file for the same year. Both statuses can be chosen."""
    path = root / EXCEL
    text = path.read_text(encoding="utf-8")

    def with_status(status: str) -> str:
        words = OWNERS_WORDS.format(status=status)
        new = "publication_status: unpublished\n" if status == "unpublished" else words
        return text.replace("publication_status: unpublished\n", new)

    path.write_text(with_status(first), encoding="utf-8")
    correction = path.with_name(f"2026-27.{name}.yaml")
    correction.write_text(with_status(second) + summary, encoding="utf-8")


SUMMARY = "change_summary: DCU raised the discount.\n"


@pytest.mark.parametrize(
    ("first", "second"),
    [("published", "unpublished"), ("archived", "unpublished"), ("archived", "published")],
)
def test_a_published_record_can_be_corrected_in_the_same_year(
    copy: Path, first: str, second: str
) -> None:
    add_correction(copy, first, second, SUMMARY)
    assert validator.main() == 0, validator.errors


@pytest.mark.parametrize(
    ("first", "second", "summary", "name", "message"),
    [
        ("unpublished", "unpublished", SUMMARY, "2", "isn't published, so correct that file"),
        ("published", "published", SUMMARY, "2", "archive the old file"),
        ("archived", "published", "", "2", "needs a change_summary"),
        ("archived", "published", SUMMARY, "3", "the files of one year are"),
        ("archived", "published", SUMMARY, "02", "the files of one year are"),
        ("archived", "published", SUMMARY, "new", "the files of one year are"),
    ],
)
def test_a_muddled_correction_is_caught(
    copy: Path, first: str, second: str, summary: str, name: str, message: str
) -> None:
    add_correction(copy, first, second, summary, name)
    assert validator.main() == 1
    assert any(message in error for error in validator.errors), validator.errors
