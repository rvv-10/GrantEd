"""The engine on the real recorded rules.

First the nine made-up students in docs/eligibility-engine.md, then thousands of random answers,
to check the promises that matter most: a decided result is final, and no question is pointless.
"""

import random
from datetime import date
from pathlib import Path

import pytest
import yaml

from app.eligibility.evaluate import Profile, evaluate
from app.eligibility.operators import Answer, Money
from app.eligibility.rules import Node, parse_rule
from app.eligibility.truth import Truth
from app.profile.fields import FIELDS, ProfileField

SCHEMES = Path(__file__).resolve().parents[4] / "research" / "schemes"
AS_OF = date(2026, 12, 25)


def rules() -> dict[str, dict]:
    found = {}
    for path in sorted(SCHEMES.glob("*/*.yaml")):
        if path.name != "scheme.yaml":
            for rule in yaml.safe_load(path.read_text(encoding="utf-8"))["rules"]:
                found[f"{path.parent.name} {path.stem} {rule['claimant']}"] = rule["rule"]
    return found


RULES = rules()

# --- The nine students ---------------------------------------------------------------------------

RENT = {
    "rent_payer": "student",
    "rental_property_in_state": True,
    "rental_is_sole_residence": True,
    "landlord_relationship": "none",
    "landlord_is_housing_body": False,
    "receives_state_housing_support": False,
    "course_on_revenue_approved_list": True,
    "student_has_income_tax_liability": True,
}
LOAN = {
    "study_jurisdiction": "ROI",
    "study_level": "undergraduate",
    "study_mode": "full_time",
    "course_qualification": "first_degree",
    "institution_publicly_funded": True,
    "ordinary_residence": "NI",
    "lived_in_uk_ci_iom_3_years_before_course": True,
    "citizenship": "irish",
    "uk_immigration_status": "none",
    "highest_qualification": "none_from_college",
}


FROM_THE_REPUBLIC = {
    "study_jurisdiction": "NI",
    "study_mode": "full_time",
    "course_qualification": "first_degree",
    "ordinary_residence": "ROI",
    "citizenship": "irish",
    "lived_in_uk_ci_iom_3_years_before_course": False,
    "lived_in_uk_eea_ch_3_years_before_course": True,
    "highest_qualification": "none_from_college",
}


def without(profile: Profile, name: str) -> Profile:
    return {key: value for key, value in profile.items() if key != name}


@pytest.mark.parametrize(
    ("scheme", "profile", "result", "unanswered", "kinds"),
    [
        ("rtc", RENT, "UNKNOWN", set(), {"check"}),
        (
            "rtc",
            without(RENT, "student_has_income_tax_liability"),
            "UNKNOWN",
            {"student_has_income_tax_liability"},
            {"check"},
        ),
        ("rtc", {**RENT, "receives_state_housing_support": True}, "FALSE", set(), set()),
        ("rtc", {**RENT, "landlord_relationship": "other_relative"}, "UNKNOWN", set(), {"check"}),
        ("rtc", {}, "UNKNOWN", set(RENT), {"check", "exception"}),
        ("scl", LOAN, "UNKNOWN", set(), {"check"}),
        (
            "scl",
            LOAN
            | {"ordinary_residence": "ROI", "lived_in_uk_ci_iom_3_years_before_course": False},
            "UNKNOWN",
            set(),
            {"check", "exception"},
        ),
        (
            "scl",
            without(LOAN, "ordinary_residence"),
            "UNKNOWN",
            {"ordinary_residence"},
            {"check", "exception"},
        ),
        ("scl", {"study_jurisdiction": "NI"}, "FALSE", set(), set()),
    ],
    ids=[
        "rent: fits", "rent: skipped tax", "rent: gets HAP", "rent: landlord is an aunt",
        "rent: nothing answered", "loan: fits", "loan: never lived in the UK",
        "loan: skipped residence", "loan: studies in NI",
    ],
)  # fmt: skip
def test_the_nine_made_up_students(
    scheme: str, profile: Profile, result: str, unanswered: set, kinds: set
) -> None:
    name = {"rtc": "sch-roi-rtc 2026 student", "scl": "sch-ni-scl 2026-27 student"}[scheme]
    found = evaluate(profile, parse_rule(RULES[name]), AS_OF)
    assert found.result is Truth(result)
    assert set(found.unanswered) == unanswered
    assert {check.kind for check in found.manual_checks} == kinds


def test_a_student_from_the_republic_gets_the_paper_form_and_not_the_online_one() -> None:
    """The two loans have separate applications, so only the right one may fit."""
    by_rule = {
        name: evaluate(FROM_THE_REPUBLIC, parse_rule(RULES[f"{name} 2026-27 student"]), AS_OF)
        for name in ("sch-ni-tfl", "sch-ni-tfl-fees")
    }
    assert {name: found.result for name, found in by_rule.items()} == dict.fromkeys(
        by_rule,
        Truth.UNKNOWN,  # SFNI still has to accept the course
    )
    assert by_rule["sch-ni-tfl"].needs_exception
    assert not by_rule["sch-ni-tfl-fees"].needs_exception
    assert by_rule["sch-ni-tfl-fees"].unanswered == ()


def test_a_family_with_one_child_is_never_told_about_the_limit_for_eight() -> None:
    """Just over SUSI's basic limit, and under the one for the largest families."""
    rule = parse_rule(RULES["sch-roi-susi-maint 2026-27 student"])
    income = Money(58470, 64315)
    found = evaluate({"household_income_eur": income, "dependent_children": 1,
                      "other_household_students": 0}, rule, AS_OF)  # fmt: skip
    assert found.result is Truth.FALSE
    assert [reason.id for reason in found.unmet] == ["income_basic"]
    with_five = evaluate({"household_income_eur": Money.exactly(66000), "dependent_children": 5,
                          "other_household_students": 0}, rule, AS_OF)  # fmt: skip
    assert [reason.id for reason in with_five.unmet] == ["income_basic", "income_4_children"]


# --- Random answers ------------------------------------------------------------------------------

SAMPLES = 150  # for each of the rules


def questions(rule: dict) -> dict[str, list]:
    """Each field a rule uses, with the values it's compared with."""
    ((kind, body),) = rule.items()
    if kind == "manual":
        return {}
    if kind == "condition":
        value = body["value"]
        found = {body["field"]: value if isinstance(value, list) else [value]}
        if "increase" in body:
            found[body["increase"]["for_each"]] = []
        return found
    found = {}
    for child in body if isinstance(body, list) else [body]:
        for name, values in questions(child).items():
            found[name] = found.get(name, []) + values
    return found


def without(rule: dict, settled: set[str]) -> dict:
    """The same rule, with these conditions made into checks, so they no longer say no."""
    ((kind, body),) = rule.items()
    if kind == "manual":
        return rule
    if kind == "condition":
        about = ("id", "plain_english", "basis", "source", "locator", "quote")
        check = {"kind": "check", **{name: body[name] for name in about}}
        return {"manual": check} if body["id"] in settled else rule
    children = [without(child, settled) for child in (body if isinstance(body, list) else [body])]
    return {kind: children if isinstance(body, list) else children[0]}


def check_reasons(rule: dict, profile: Profile) -> None:
    found = evaluate(profile, parse_rule(rule), AS_OF)
    is_blocked = found.result is Truth.FALSE or found.needs_exception
    assert bool(found.unmet) is is_blocked
    if is_blocked:
        # What it names really is what stood in the way: without it, the no is gone.
        opened = without(rule, {reason.id for reason in found.unmet})
        again = evaluate(profile, parse_rule(opened), AS_OF)
        assert again.result is not Truth.FALSE
        assert not (found.needs_exception and again.needs_exception)


def pick(chance: random.Random, field: ProfileField, used: list) -> Answer:
    """Mostly a value the rule mentions. Evenly random students would nearly all get a no."""
    if field.kind == "boolean":
        return chance.choice(used) if chance.random() < 0.85 else chance.random() < 0.5
    if field.kind == "enum":
        return chance.choice(used if chance.random() < 0.85 else sorted(field.choices))
    near = chance.choice(used or [2]) + chance.choice([-1, 0, 1])
    if field.kind == "integer":
        return max(near, 0)
    return Money(max(near - chance.choice([0, 5000]), 0), near + chance.choice([1, 5000]))


@pytest.mark.parametrize("name", RULES)
def test_promises_hold_for_random_answers(name: str) -> None:
    chance = random.Random(name)  # the same "random" answers every run, so a failure repeats
    rule: Node = parse_rule(RULES[name])
    asked = questions(RULES[name])
    for _ in range(SAMPLES):
        full = {field: pick(chance, FIELDS[field], used) for field, used in asked.items()}
        part = {field: answer for field, answer in full.items() if chance.random() < 0.6}
        check_reasons(RULES[name], part)
        check_reasons(RULES[name], full)
        before, after = evaluate(part, rule, AS_OF), evaluate(full, rule, AS_OF)
        asked_again = set(before.unanswered) & set(part)  # only for a closer income figure
        assert all(isinstance(part[field], Money) for field in asked_again)
        if before.result is not Truth.UNKNOWN:
            # A decided result is final, whatever the skipped questions turn out to be.
            assert after.result is before.result
            assert before.unanswered == () and before.manual_checks == ()
        else:
            assert before.unanswered or before.manual_checks
            # A question it doesn't ask for can't matter: answering the rest changes nothing.
            rest = {f: a for f, a in full.items() if f not in before.unanswered}
            again = evaluate({**rest, **part}, rule, AS_OF)
            assert again.result is Truth.UNKNOWN
            assert set(again.unanswered) == set(before.unanswered)
