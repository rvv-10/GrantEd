"""Income bands are made from the limits, so no band straddles one."""

from datetime import date

import pytest

from app.eligibility.bands import bands, edges
from app.eligibility.evaluate import evaluate
from app.eligibility.operators import Money
from app.eligibility.rules import Node, parse_rule
from app.eligibility.truth import Truth

TODAY = date(2026, 12, 25)
ABOUT = {
    "plain_english": "Words.",
    "basis": "official",
    "source": "SRC-A",
    "locator": "Top",
    "quote": "Words",
}


def limit(name: str, operator: str, value: int, **more: object) -> dict:
    condition = {"id": name, "field": "income", "operator": operator, "value": value, **ABOUT}
    return {"condition": {**condition, **more}}


def is_true(field: str) -> dict:
    return {
        "condition": {"id": field, "field": field, "operator": "equals", "value": True, **ABOUT}
    }


GROWS = {"amount": 10, "for_each": "others", "source": "SRC-A", "locator": "Top", "quote": "+10"}


@pytest.mark.parametrize(
    ("operator", "edge"),
    [
        ("less_than", 100),
        ("less_than_or_equal", 101),
        ("greater_than", 101),
        ("greater_than_or_equal", 100),
    ],
)
def test_the_answer_changes_exactly_at_the_edge(operator: str, edge: int) -> None:
    rule = parse_rule(limit("a", operator, 100))
    assert edges({}, rule, "income", TODAY) == {edge}
    below, above = bands({edge})
    results = [evaluate({"income": band}, rule, TODAY).result for band in (below, above)]
    assert set(results) == {Truth.TRUE, Truth.FALSE}


def growing() -> Node:
    return parse_rule(limit("a", "less_than", 100, increase=GROWS))


def test_an_edge_grows_with_the_household() -> None:
    assert edges({"others": 0}, growing(), "income", TODAY) == {100}
    assert edges({"others": 3}, growing(), "income", TODAY) == {130}
    assert edges({}, growing(), "income", TODAY) == {100}  # skipped: under 100 is still certain


def test_a_limit_that_no_longer_matters_makes_no_edge() -> None:
    rule = parse_rule(
        {
            "any": [
                {"all": [is_true("part_time"), limit("small", "less_than", 50)]},
                limit("large", "less_than", 100),
            ]
        }
    )
    assert edges({}, rule, "income", TODAY) == {50, 100}
    assert edges({"part_time": False}, rule, "income", TODAY) == {100}
    assert edges({}, rule, "something_else", TODAY) == set()


def test_bands_cover_every_amount_once() -> None:
    assert bands({200, 100, 0}) == [Money(0, 100), Money(100, 200), Money(200, None)]
    assert bands(set()) == [Money(0, None)]
