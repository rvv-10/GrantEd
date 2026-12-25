"""Only well-formed rules get in."""

from typing import Any

import pytest
from pydantic import ValidationError

from app.eligibility.rules import AllNode, NotNode, parse_rule

QUOTE = {"source": "SRC-A", "locator": "Top", "quote": "Exactly this."}
ABOUT = {"id": "a", "plain_english": "You study full-time.", "basis": "official", **QUOTE}
CONDITION = {**ABOUT, "field": "study_mode", "operator": "equals", "value": "full_time"}
MANUAL = {**ABOUT, "kind": "check"}
INCREASE = {"amount": 4950, "for_each": "other_household_students", **QUOTE}
LIMIT = {**CONDITION, "field": "household_income_eur", "operator": "less_than", "value": 120000}


def condition(**changes: Any) -> dict:
    return {"condition": {**CONDITION, **changes}}


def test_a_tree_of_all_five_kinds_is_accepted() -> None:
    rule = parse_rule(
        {"all": [{"not": condition()}, {"any": [{"manual": MANUAL}, {"condition": LIMIT}]}]}
    )
    assert isinstance(rule, AllNode)
    assert isinstance(rule.all[0], NotNode)


@pytest.mark.parametrize(
    "node",
    [
        {},
        {"all": [condition(), condition()], "any": [condition(), condition()]},
        {"none": [condition()]},
        {"$where": "1 == 1"},
        "all",
        None,
    ],
)
def test_a_node_needs_exactly_one_known_key(node: Any) -> None:
    for rule in (node, {"all": [condition(), node]}):
        with pytest.raises(ValidationError, match="exactly one key"):
            parse_rule(rule)


@pytest.mark.parametrize(
    "rule",
    [
        {"all": [condition()]},
        {"any": []},
        {"condition": {**CONDITION, "surprise": 1}},
        {"condition": {k: v for k, v in CONDITION.items() if k != "quote"}},
        condition(quote=""),
        condition(basis="guess"),
        {"manual": {**MANUAL, "kind": "maybe"}},
        {"manual": {k: v for k, v in MANUAL.items() if k != "kind"}},
    ],
)
def test_a_broken_node_is_rejected(rule: dict) -> None:
    with pytest.raises(ValidationError):
        parse_rule(rule)


@pytest.mark.parametrize(
    ("rule", "message"),
    [
        (condition(operator="missing"), "Input should be 'equals'"),
        (condition(operator="__import__('os')"), "Input should be 'equals'"),
        (condition(operator="in"), "in needs a list"),
        (condition(value=["full_time"]), "equals needs a single value"),
        (condition(operator="in", value=[]), "at least 1 item"),
        (condition(operator="less_than"), "needs a whole number"),
        (condition(operator="less_than", value=True), "needs a whole number"),
        (condition(operator="less_than", value=1.5), "value"),
        (condition(increase=INCREASE), "only works on an upper limit"),
        (condition(operator="greater_than", value=1, increase=INCREASE), "upper limit"),
        ({"condition": {**LIMIT, "increase": {**INCREASE, "amount": 0}}}, "greater than 0"),
    ],
)
def test_a_condition_must_make_sense(rule: dict, message: str) -> None:
    with pytest.raises(ValidationError, match=message):
        parse_rule(rule)
