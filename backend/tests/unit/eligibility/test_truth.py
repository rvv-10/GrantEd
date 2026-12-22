"""Kleene three-valued logic: every input combination, and the properties the engine relies on."""

from collections.abc import Callable
from itertools import permutations, product

import pytest

from app.eligibility.truth import Truth, and3, not3, or3

T, F, U = Truth.TRUE, Truth.FALSE, Truth.UNKNOWN
ALL = (T, F, U)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (T, T, T), (T, F, F), (T, U, U),
        (F, T, F), (F, F, F), (F, U, F),
        (U, T, U), (U, F, F), (U, U, U),
    ],
)  # fmt: skip
def test_and3_truth_table(a: Truth, b: Truth, expected: Truth) -> None:
    assert and3(a, b) is expected


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (T, T, T), (T, F, T), (T, U, T),
        (F, T, T), (F, F, F), (F, U, U),
        (U, T, T), (U, F, U), (U, U, U),
    ],
)  # fmt: skip
def test_or3_truth_table(a: Truth, b: Truth, expected: Truth) -> None:
    assert or3(a, b) is expected


@pytest.mark.parametrize(("a", "expected"), [(T, F), (F, T), (U, U)])
def test_not3_truth_table(a: Truth, expected: Truth) -> None:
    assert not3(a) is expected


def test_one_failed_condition_beats_an_unknown_one() -> None:
    assert and3(T, U, F) is F


@pytest.mark.parametrize("values", list(product(ALL, repeat=3)))
def test_order_never_changes_the_answer(values: tuple[Truth, ...]) -> None:
    assert {and3(*p) for p in permutations(values)} == {and3(*values)}
    assert {or3(*p) for p in permutations(values)} == {or3(*values)}


@pytest.mark.parametrize("values", list(product(ALL, repeat=3)))
def test_unknown_is_never_treated_as_true(values: tuple[Truth, ...]) -> None:
    """`and3` is TRUE only if everything is TRUE; `or3` only if something really is."""
    assert (and3(*values) is T) == all(v is T for v in values)
    assert (or3(*values) is T) == any(v is T for v in values)


@pytest.mark.parametrize("values", list(product(ALL, repeat=3)))
@pytest.mark.parametrize("combine", [and3, or3])
def test_answering_a_question_never_reverses_a_decided_result(
    combine: Callable[..., Truth], values: tuple[Truth, ...]
) -> None:
    """Once TRUE or FALSE, replacing any UNKNOWN with a real answer can't change the result."""
    before = combine(*values)
    if before is U:
        return
    for answers in product((T, F), repeat=3):
        filled = [a if v is U else v for v, a in zip(values, answers, strict=True)]
        assert combine(*filled) is before


@pytest.mark.parametrize(("a", "b"), list(product(ALL, repeat=2)))
def test_de_morgan(a: Truth, b: Truth) -> None:
    assert not3(and3(a, b)) is or3(not3(a), not3(b))


def test_nothing_to_combine_gives_the_neutral_value() -> None:
    assert and3() is T
    assert or3() is F


@pytest.mark.parametrize("value", ALL)
def test_truth_cannot_be_used_in_a_plain_if(value: Truth) -> None:
    with pytest.raises(TypeError, match="and3"):
        bool(value)


@pytest.mark.parametrize("wrong", [True, False, None, 1, "TRUE"])
@pytest.mark.parametrize("function", [and3, or3, not3])
def test_ordinary_python_values_are_rejected(function: Callable[..., Truth], wrong: object) -> None:
    with pytest.raises(TypeError, match="Truth"):
        function(wrong)
