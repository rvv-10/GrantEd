"""Kleene three-valued logic: TRUE, FALSE and UNKNOWN.

UNKNOWN means "we can't tell yet". It is never treated as TRUE.
See docs/eligibility-engine.md for the truth tables.
"""

from enum import Enum


class Truth(Enum):
    TRUE = "TRUE"
    FALSE = "FALSE"
    UNKNOWN = "UNKNOWN"

    def __bool__(self) -> bool:
        # By default Python treats every enum member as true, so `if result:` would
        # let UNKNOWN (and even FALSE) through. Fail loudly instead.
        raise TypeError("Truth has three values: compare with `is`, or use and3, or3 and not3")


def and3(*values: Truth) -> Truth:
    """All must hold. One FALSE decides it; otherwise one UNKNOWN leaves it open."""
    _require_truth(values)
    if Truth.FALSE in values:
        return Truth.FALSE
    if Truth.UNKNOWN in values:
        return Truth.UNKNOWN
    return Truth.TRUE


def or3(*values: Truth) -> Truth:
    """At least one must hold. One TRUE decides it; otherwise one UNKNOWN leaves it open."""
    _require_truth(values)
    if Truth.TRUE in values:
        return Truth.TRUE
    if Truth.UNKNOWN in values:
        return Truth.UNKNOWN
    return Truth.FALSE


def not3(value: Truth) -> Truth:
    """Swap TRUE and FALSE. The opposite of "we can't tell" is still "we can't tell"."""
    _require_truth((value,))
    if value is Truth.UNKNOWN:
        return Truth.UNKNOWN
    return Truth.FALSE if value is Truth.TRUE else Truth.TRUE


def _require_truth(values: tuple[Truth, ...]) -> None:
    # Without this, and3(False) would find no Truth.FALSE and answer TRUE.
    for value in values:
        if not isinstance(value, Truth):
            raise TypeError(f"expected a Truth value, got {value!r}")
