"""The questions match the documentation, and only valid answers get through."""

import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.eligibility.operators import Money
from app.institutions.service import COLLEGES, TAKES_PART
from app.profile.fields import COLLEGE_FACTS, FIELDS, TAX_YEAR
from app.profile.questionnaire import LABELS, NEEDS_CONSENT, ORDER, SENSITIVE, words
from app.profile.schemas import Answers

DOCUMENT = Path(__file__).resolve().parents[4] / "docs" / "fields.md"


def test_the_registry_matches_the_document() -> None:
    documented = {}
    for line in DOCUMENT.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"`\w+`", cells[0]):
            name = cells[0].strip("`")
            assert name not in documented, f"{name} is in the table twice"
            documented[name] = cells[1:4]
    assert list(FIELDS) == list(documented)
    for name, (kind, allowed, question) in documented.items():
        field = FIELDS[name]
        assert field.kind == kind, name
        if field.question is None:
            assert question.startswith("Not asked."), name
        else:
            assert field.question == question.replace("`", ""), name
        if kind == "enum":
            assert list(field.choices) == re.findall(r"`(\w+)`", allowed), name
        if kind == "money":
            assert allowed == f"`{name[-3:].upper()}`", name
        if kind == "integer":
            assert f"{field.lowest} to {field.highest}" == allowed, name


def test_the_questionnaire_asks_every_question_once_in_plain_words() -> None:
    assert len(ORDER) == len(set(ORDER))
    assert set(ORDER) == set(FIELDS) - COLLEGE_FACTS
    assert set(ORDER) >= SENSITIVE
    enums = {name: field.choices for name, field in FIELDS.items() if field.kind == "enum"}
    assert {name: tuple(labels) for name, labels in LABELS.items()} == enums
    for name in ORDER:
        question, hint = words(name)
        assert f"{question} {hint}".strip() == FIELDS[name].question
        assert "_" not in question + hint + "".join(LABELS.get(name, {}).values())


def test_children_and_other_students_come_before_income() -> None:
    """They raise the limits, and the income bands are made from the limits (ADR 0009)."""
    first_income = ORDER.index("household_income_eur")
    assert ORDER.index("dependent_children") < first_income
    assert ORDER.index("other_household_students") < first_income


def test_every_college_and_college_fact_is_covered() -> None:
    assert {*COLLEGES, "other"} == set(FIELDS["college"].choices)
    assert {*TAKES_PART, "institution_publicly_funded"} == COLLEGE_FACTS


def test_only_answered_questions_reach_the_engine() -> None:
    answers = Answers.model_validate(
        {
            "college": "ucd",
            "is_first_year": False,
            "dependent_children": 0,
            "household_income_eur": {"low": 40000, "high": None},
        }
    )
    assert answers.as_profile() == {
        "college": "ucd",
        "is_first_year": False,
        "dependent_children": 0,
        "household_income_eur": Money(40000, None),
    }
    assert Answers().as_profile() == {}


@pytest.mark.parametrize(
    ("answers", "problem"),
    [
        ({"college": "UCD"}, "literal_error"),
        ({"is_first_year": "true"}, "bool_type"),
        ({"is_first_year": 1}, "bool_type"),
        ({"is_first_year": None}, "bool_type"),
        ({"dependent_children": True}, "int_type"),
        ({"dependent_children": 2.5}, "int_type"),
        ({"dependent_children": -1}, "greater_than_equal"),
        ({"dependent_children": 21}, "less_than_equal"),
        ({"household_income_eur": 40000}, "model_type"),
        ({"household_income_eur": {"low": 1}}, "missing"),
        ({"household_income_eur": {"low": 5, "high": 5}}, "value_error"),
        ({"is_frist_year": True}, "extra_forbidden"),
        ({"college_in_saf": True}, "extra_forbidden"),
        ({"pps_number": "1234567A"}, "extra_forbidden"),
        ({"has_disability_affecting_study": True}, "value_error"),
        ({"has_disability_affecting_study": False}, "value_error"),
        ({"has_disability_affecting_study": True, "agrees_to_health_use": None}, "value_error"),
        ({"agrees_to_health_use": False}, "literal_error"),
    ],
)
def test_a_wrong_answer_is_refused_and_never_becomes_unknown(answers: dict, problem: str) -> None:
    with pytest.raises(ValidationError) as caught:
        Answers.model_validate(answers)
    assert [error["type"] for error in caught.value.errors()] == [problem]


def test_an_answer_about_health_needs_the_students_agreement() -> None:
    """GDPR Article 9(2)(a). The agreement isn't an answer, so the engine never sees it."""
    agreed = {"has_disability_affecting_study": True, "agrees_to_health_use": True}
    assert Answers.model_validate(agreed).as_profile() == {"has_disability_affecting_study": True}
    assert Answers.model_validate({"agrees_to_health_use": True}).as_profile() == {}
    assert NEEDS_CONSENT <= SENSITIVE


def test_a_question_names_the_year_that_the_newest_records_look_at() -> None:
    """Income is from an earlier year than the course. New records must change the question too."""
    files = (DOCUMENT.parents[1] / "research" / "schemes").glob("*/2???-??.yaml")
    start = max(
        int(path.stem[:4])
        for path in files
        if "field: household_income_" in path.read_text(encoding="utf-8")
    )
    this_year = f"Schemes for {start}/{start - 1999} look at"
    welfare = FIELDS["household_long_term_welfare_payment"].question
    for question in (FIELDS["household_income_eur"].question, welfare):
        assert f" in {start - 1}? " in question
        assert question.endswith(f"{this_year} {start - 1}")
    tax_year = f"{start - 2}-{start - 2001}"
    assert f" in the {tax_year} tax year? " in FIELDS["household_income_gbp"].question
    assert FIELDS["household_income_gbp"].question.endswith(f"{this_year} {tax_year}")


def test_a_question_about_tax_names_the_year_that_the_records_are_for() -> None:
    """From 1 January, "this tax year" means another year, and next year's records arrive too."""
    schemes = {
        path.parent
        for path in (DOCUMENT.parents[1] / "research" / "schemes").glob("*/2???.yaml")
        if "verification_status: verified" in path.read_text(encoding="utf-8")
    }
    assert schemes
    for scheme in schemes:
        # Otherwise its rules would never be used.
        record = (scheme / f"{TAX_YEAR}.yaml").read_text(encoding="utf-8")
        assert "verification_status: verified" in record, scheme.name
    names = ("student_has_income_tax_liability", "student_tuition_fees_eur")
    for name in (*names, "parent_tuition_fees_eur"):
        assert TAX_YEAR in FIELDS[name].question.partition("?")[0], name
    assert not [name for name, field in FIELDS.items() if "this tax year" in (field.question or "")]
