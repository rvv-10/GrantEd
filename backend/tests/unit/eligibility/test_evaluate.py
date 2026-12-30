"""The engine on small made-up rules. The real rules are in test_real_rules.py."""

from datetime import date
from typing import Any

import pytest

from app.eligibility.evaluate import Evaluation, evaluate
from app.eligibility.operators import Answer, Money
from app.eligibility.rules import Condition, parse_rule
from app.eligibility.truth import Truth

T, F, U = Truth.TRUE, Truth.FALSE, Truth.UNKNOWN
ABOUT = {
    "plain_english": "Words for the student.",
    "basis": "official",
    "source": "SRC-A",
    "locator": "Top",
    "quote": "Exactly this.",
}


def yes(name: str) -> dict:
    """A condition that's TRUE when the field called `name` is answered yes."""
    return {"condition": {"id": name, "field": name, "operator": "equals", "value": True, **ABOUT}}


def manual(name: str, kind: str = "check") -> dict:
    return {"manual": {"id": name, "kind": kind, **ABOUT}}


def judge(rule: dict, **profile: Answer) -> Evaluation:
    return evaluate(profile, parse_rule(rule), date(2026, 12, 25))


@pytest.mark.parametrize("operator", Condition.model_fields["operator"].annotation.__args__)
def test_a_missing_answer_is_unknown_for_every_operator(operator: str) -> None:
    value: Any = ["x"] if operator in ("in", "not_in") else 1
    condition = {"id": "a", "field": "a", "operator": operator, "value": value, **ABOUT}
    found = judge({"condition": condition})
    assert found.result is U
    assert found.unanswered == ("a",)


def test_groups_combine_their_children() -> None:
    both = {"all": [yes("a"), yes("b")]}
    either = {"any": [yes("a"), yes("b")]}
    assert judge(both, a=True, b=True).result is T
    assert judge(both, a=True, b=False).result is F
    assert judge(both, a=True).result is U
    assert judge(either, a=False, b=False).result is F
    assert judge(either, a=True).result is T
    assert judge({"not": yes("a")}, a=True).result is F
    assert judge({"not": yes("a")}).result is U


def test_a_manual_check_alone_never_becomes_a_yes() -> None:
    found = judge({"all": [yes("a"), manual("m")]}, a=True)
    assert found.result is U
    assert found.unanswered == ()
    assert [(check.id, check.kind) for check in found.manual_checks] == [("m", "check")]


def test_it_says_when_only_an_exception_could_help() -> None:
    rule = {"all": [{"any": [yes("a"), manual("way_in", "exception")]}, manual("m")]}
    assert judge(rule, a=False).needs_exception is True
    assert judge(rule, a=True).needs_exception is False
    assert judge(rule).needs_exception is False


def test_every_requirement_is_explained_even_after_a_no() -> None:
    found = judge({"all": [yes("a"), yes("b"), manual("m")]}, a=False, b=False)
    assert [(e.id, e.result) for e in found.explanations] == [("a", F), ("b", F), ("m", U)]
    assert found.explanations[0].quote == "Exactly this."


def test_nothing_is_asked_in_a_branch_that_is_settled() -> None:
    settled = {"any": [yes("a"), yes("b"), manual("way_in", "exception")]}
    rule = {"all": [settled, yes("c"), manual("m")]}
    found = judge(rule, a=True)
    assert found.unanswered == ("c",)
    assert [check.id for check in found.manual_checks] == ["m"]
    nothing = judge(rule, c=False)
    assert (nothing.result, nothing.unanswered, nothing.manual_checks) == (F, (), ())


def test_a_field_used_twice_is_asked_once() -> None:
    assert judge({"all": [yes("a"), {"any": [yes("a"), yes("b")]}]}).unanswered == ("a", "b")


def ids(explanations: tuple) -> list[str]:
    return [explanation.id for explanation in explanations]


def test_only_the_conditions_behind_a_result_are_its_reasons() -> None:
    """Like an income limit with a higher one for large families, which most students never need."""
    large_family = {"all": [yes("four_children"), yes("under_higher_limit")]}
    rule = {"all": [yes("a"), {"any": [yes("under_limit"), large_family]}, manual("m")]}
    found = judge(rule, a=True, under_limit=True, four_children=False, under_higher_limit=True)
    assert (ids(found.met), ids(found.unmet)) == (["a", "under_limit"], [])
    over = judge(rule, a=True, under_limit=False, four_children=True, under_higher_limit=True)
    assert (ids(over.met), ids(over.unmet)) == (["a", "four_children", "under_higher_limit"], [])


def test_a_no_names_what_stood_in_the_way() -> None:
    found = judge({"all": [yes("a"), yes("b"), yes("c"), yes("d")]}, a=True, b=False, c=False)
    assert (found.result, ids(found.met), ids(found.unmet)) == (F, [], ["b", "c"])


def test_when_every_way_in_fails_the_closest_is_named() -> None:
    far = {"all": [yes("eu"), yes("settled"), yes("lives_here")]}
    near = {"all": [yes("citizen"), yes("lives_here_too")]}
    rule = {"any": [far, near, manual("way_in", "exception")]}
    found = judge(
        rule, eu=False, settled=False, lives_here=False, citizen=True, lives_here_too=False
    )
    assert found.needs_exception
    assert ids(found.unmet) == ["lives_here_too"]  # not the exception itself
    tied = judge({"any": [yes("a"), yes("b")]}, a=False, b=False)
    assert ids(tied.unmet) == ["a", "b"]


def test_a_way_in_with_something_still_open_is_further_away() -> None:
    """An income band can be over the basic limit and still straddle a large family's."""
    large_family = {"all": [yes("four_children"), yes("under_higher_limit")]}
    rule = {"any": [large_family, yes("under_limit")]}
    found = judge(rule, under_limit=False, four_children=False)
    assert (found.result, ids(found.unmet)) == (F, ["under_limit"])
    checked = {"any": [{"all": [yes("a"), manual("m")]}, yes("b")]}
    assert ids(judge(checked, a=False, b=False).unmet) == ["b"]


def test_a_way_in_meant_for_someone_else_is_not_named() -> None:
    """A family with one child, over the basic limit but under the one for eight children."""

    def under(name: str, limit: int) -> dict:
        about = {"id": name, "field": "income", "operator": "less_than", "value": limit, **ABOUT}
        return {"condition": about}

    ways = [under("basic", 100), {"all": [yes("eight_children"), under("higher", 200)]}]
    for order in (ways, ways[::-1]):
        found = judge({"any": order}, income=Money.exactly(150), eight_children=False)
        assert ids(found.unmet) == ["basic"]
    large = judge({"any": ways}, income=Money.exactly(250), eight_children=True)
    assert ids(large.unmet) == ["basic", "higher"]


def test_nothing_stands_in_the_way_while_an_answer_is_missing() -> None:
    found = judge({"all": [{"any": [yes("a"), yes("b")]}, yes("c")]}, a=False, c=True)
    assert (found.result, ids(found.met), ids(found.unmet)) == (U, ["c"], [])


def test_the_outcome_keeps_the_shape_of_the_rule() -> None:
    rule = {"all": [yes("a"), {"any": [yes("b"), yes("c"), manual("m")]}, {"not": yes("d")}]}
    outcome = judge(rule, a=True, b=False).outcome
    first, choice, last = outcome.items
    assert (outcome.result, outcome.missing) == (U, ("c", "d"))
    assert (first.result, first.missing, first.items) == (T, (), ())
    assert [item.result for item in choice.items] == [F, U, U]
    assert choice.missing == ("c",)
    assert (last.result, last.items[0].missing) == (U, ("d",))
    settled = judge(rule, a=True, b=True).outcome.items[1]
    assert (settled.result, settled.missing) == (T, ())  # "c" can't change it now


def test_an_explanation_never_holds_the_answer() -> None:
    income = {
        "condition": {
            "id": "income", "field": "income", "operator": "less_than", "value": 100, **ABOUT
        }
    }  # fmt: skip
    assert "987654" not in repr(judge(income, income=Money.exactly(987654)))


def test_an_answer_of_the_wrong_type_is_an_error_and_not_unknown() -> None:
    with pytest.raises(TypeError):
        judge(yes("a"), a=None)


def test_a_rule_must_be_parsed_first() -> None:
    with pytest.raises(TypeError, match="parse_rule"):
        evaluate({}, yes("a"), date(2026, 12, 25))


# --- An income limit that grows with the household (ADR 0009) -------------------------------------

GROWING = {
    "condition": {
        **{"id": "income", "field": "income", "operator": "less_than", "value": 58470, **ABOUT},
        "increase": {
            **{"amount": 4785, "for_each": "students"},
            **{key: ABOUT[key] for key in ("source", "locator", "quote")},
        },
    }
}


@pytest.mark.parametrize(
    ("students", "income", "expected"),
    [(0, 58469, T), (0, 58470, F), (2, 68039, T), (2, 68040, F)],
)
def test_the_limit_grows(students: int, income: int, expected: Truth) -> None:
    assert judge(GROWING, students=students, income=Money.exactly(income)).result is expected


@pytest.mark.parametrize(
    ("profile", "expected", "asks_for"),
    [
        ({"income": Money(0, 58470)}, T, ()),
        ({"income": Money(70000, 80000)}, U, ("students",)),
        ({"income": Money(55000, 60000)}, U, ("students",)),
        ({"income": Money(55000, 60000), "students": 0}, U, ("income",)),
        ({"students": 1}, U, ("income",)),
        ({}, U, ("income", "students")),
    ],
)
def test_the_question_that_would_settle_it_is_named(
    profile: dict, expected: Truth, asks_for: tuple
) -> None:
    found = judge(GROWING, **profile)
    assert (found.result, found.unanswered) == (expected, asks_for)


@pytest.mark.parametrize("students", [True, -1, "2"])
def test_a_limit_grows_only_with_a_whole_number(students: object) -> None:
    with pytest.raises(TypeError, match="whole number"):
        judge(GROWING, income=Money.exactly(1), students=students)
