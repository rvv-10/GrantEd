"""Every operator, at and around its edges."""

import pytest

from app.eligibility.operators import (
    COMPARING,
    MATCHING,
    Limit,
    Money,
    less_than,
    less_than_or_equal,
)
from app.eligibility.rules import ORDER, Condition
from app.eligibility.truth import Truth

T, F, U = Truth.TRUE, Truth.FALSE, Truth.UNKNOWN


def test_the_dictionaries_hold_exactly_the_operators_a_rule_may_name() -> None:
    allowed = Condition.model_fields["operator"].annotation.__args__
    assert {*MATCHING, *COMPARING} == set(allowed)
    assert set(COMPARING) == set(ORDER)


@pytest.mark.parametrize(
    ("operator", "answer", "value", "expected"),
    [
        ("equals", "NI", "NI", T),
        ("equals", "NI", "ROI", F),
        ("equals", False, False, T),
        ("not_equals", "NI", "NI", F),
        ("not_equals", "NI", "ROI", T),
        ("in", "GB", ["NI", "GB"], T),
        ("in", "ROI", ["NI", "GB"], F),
        ("not_in", "GB", ["NI", "GB"], F),
        ("not_in", "ROI", ["NI", "GB"], T),
    ],
)
def test_matching(operator: str, answer: object, value: object, expected: Truth) -> None:
    assert MATCHING[operator](answer, value) is expected


@pytest.mark.parametrize(
    ("operator", "below", "at", "above"),
    [
        ("less_than", T, F, F),
        ("less_than_or_equal", T, T, F),
        ("greater_than", F, F, T),
        ("greater_than_or_equal", F, T, T),
    ],
)
def test_comparing_at_below_and_above_a_limit(
    operator: str, below: Truth, at: Truth, above: Truth
) -> None:
    """A plain number and an exact amount of money behave the same."""
    for amount, expected in ((99, below), (100, at), (101, above)):
        assert COMPARING[operator](amount, Limit(100)) is expected
        assert COMPARING[operator](Money.exactly(amount), Limit(100)) is expected


@pytest.mark.parametrize(
    ("band", "expected"),
    [
        (Money(50840, 58470), T),
        (Money(58470, 64315), F),
        (Money(55000, 60000), U),
        (Money(58469, 58471), U),
        (Money(100000, None), F),
        (Money(0, None), U),
    ],
)
def test_a_band_is_certain_only_when_all_of_it_agrees(band: Money, expected: Truth) -> None:
    assert less_than(band, Limit(58470)) is expected


def test_up_to_a_limit_includes_the_limit_itself() -> None:
    assert less_than_or_equal(Money(0, 41066), Limit(41065)) is T
    assert less_than_or_equal(Money(0, 41067), Limit(41065)) is U


@pytest.mark.parametrize(("answer", "expected"), [(99, T), (100, U), (10**9, U)])
def test_a_limit_that_may_rise_never_gives_a_no(answer: int, expected: Truth) -> None:
    assert less_than(Money.exactly(answer), Limit(100, is_minimum=True)) is expected


@pytest.mark.parametrize(
    ("operator", "answer", "value"),
    [
        ("equals", True, 1),
        ("equals", 1, True),
        ("equals", None, "NI"),
        ("equals", Money(1, 2), 1),
        ("in", 1, ["1"]),
        ("not_in", None, ["NI"]),
    ],
)
def test_an_answer_of_the_wrong_type_is_an_error(
    operator: str, answer: object, value: object
) -> None:
    with pytest.raises(TypeError, match="type the rule expects"):
        MATCHING[operator](answer, value)


@pytest.mark.parametrize("answer", [True, "100", None, 99.5])
@pytest.mark.parametrize("operator", ORDER)
def test_only_numbers_can_be_compared(operator: str, answer: object) -> None:
    with pytest.raises(TypeError, match="whole number or money"):
        COMPARING[operator](answer, Limit(100))


@pytest.mark.parametrize(("low", "high"), [(-1, 5), (5, 5), (6, 5)])
def test_a_band_must_be_a_real_range(low: int, high: int) -> None:
    with pytest.raises(ValueError, match="band"):
        Money(low, high)


@pytest.mark.parametrize(("low", "high"), [(1.5, 2), (0, 2.5), (True, 2)])
def test_a_band_needs_whole_numbers(low: object, high: object) -> None:
    with pytest.raises(TypeError, match="whole numbers"):
        Money(low, high)
