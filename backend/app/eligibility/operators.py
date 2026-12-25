"""How one answer is compared with one rule. Operators come from fixed dictionaries, never `eval`.

An answer of the wrong type is an error, not UNKNOWN: UNKNOWN would hide a bug behind "we can't
tell". A missing answer never gets this far, because `evaluate` handles it.
"""

from collections.abc import Callable
from dataclasses import dataclass

from app.eligibility.truth import Truth, not3


@dataclass(frozen=True)
class Money:
    """An amount in whole euro or pounds, as a band: at least `low`, and less than `high`.

    `high=None` means there's no upper end ("€150,000 or more").
    """

    low: int
    high: int | None

    def __post_init__(self) -> None:
        if type(self.low) is not int or (self.high is not None and type(self.high) is not int):
            raise TypeError("a money band needs whole numbers")
        if self.low < 0 or (self.high is not None and self.high <= self.low):
            raise ValueError("a money band must start at 0 or more and end above its start")

    @classmethod
    def exactly(cls, amount: int) -> "Money":
        return cls(amount, amount + 1)


@dataclass(frozen=True)
class Limit:
    """A number to compare with. It's only a minimum while a question that raises it is open."""

    amount: int
    is_minimum: bool = False


Answer = bool | int | str | Money


# --- Matching a value ----------------------------------------------------------------------------


def _same(answer: Answer, value: bool | int | str) -> bool:
    # In Python, True == 1. Comparing types first stops a yes from matching the number 1.
    if type(answer) is not type(value):
        raise TypeError("the answer isn't the type the rule expects")
    return answer == value


def _truth(value: bool) -> Truth:
    return Truth.TRUE if value else Truth.FALSE


def equals(answer: Answer, value: bool | int | str) -> Truth:
    return _truth(_same(answer, value))


def is_in(answer: Answer, values: list[bool | int | str]) -> Truth:
    return _truth(any([_same(answer, value) for value in values]))


MATCHING: dict[str, Callable[..., Truth]] = {
    "equals": equals,
    "not_equals": lambda answer, value: not3(equals(answer, value)),
    "in": is_in,
    "not_in": lambda answer, values: not3(is_in(answer, values)),
}


# --- Comparing with a limit ----------------------------------------------------------------------


def _ends(answer: Answer) -> tuple[int, int | None]:
    """The smallest and largest number the answer could be. None means no upper end."""
    if isinstance(answer, Money):
        return answer.low, None if answer.high is None else answer.high - 1
    if type(answer) is not int:  # also turns away True and False, which Python counts as ints
        raise TypeError("only a whole number or money can be compared with a limit")
    return answer, answer


def less_than(answer: Answer, limit: Limit) -> Truth:
    """Certain only when every number the answer could be agrees."""
    smallest, largest = _ends(answer)
    if largest is not None and largest < limit.amount:
        return Truth.TRUE  # a higher limit wouldn't change this
    if smallest >= limit.amount and not limit.is_minimum:
        return Truth.FALSE
    return Truth.UNKNOWN


def less_than_or_equal(answer: Answer, limit: Limit) -> Truth:
    """For whole numbers, "at most 100" is the same as "less than 101"."""
    return less_than(answer, Limit(limit.amount + 1, limit.is_minimum))


COMPARING: dict[str, Callable[[Answer, Limit], Truth]] = {
    "less_than": less_than,
    "less_than_or_equal": less_than_or_equal,
    "greater_than": lambda answer, limit: not3(less_than_or_equal(answer, limit)),
    "greater_than_or_equal": lambda answer, limit: not3(less_than(answer, limit)),
}
