"""Which income bands to offer, worked out from the limits in the rules (ADR 0009).

A band never straddles a limit that still matters, so picking one always settles the question.
Pure, like the rest of the engine.
"""

from collections.abc import Iterable, Iterator
from datetime import date

from app.eligibility.evaluate import Profile, evaluate, limit_for
from app.eligibility.operators import COMPARING, Money
from app.eligibility.rules import AllNode, AnyNode, Condition, ConditionNode, Node, NotNode


def edges(profile: Profile, rule: Node, field: str, as_of: date) -> set[int]:
    """The amounts where a still-open condition on this money field turns from yes to no."""
    conditions = [
        condition
        for condition in _conditions(rule)
        if condition.field == field and condition.operator in COMPARING
    ]
    if not conditions:  # most rules don't ask about money, so they needn't be judged
        return set()
    explained = evaluate(profile, rule, as_of).explanations
    still_open = {explanation.id for explanation in explained if explanation.could_matter}
    return {
        # "Up to 100" changes at 101, and so does "more than 100". The others change at 100.
        limit_for(condition, profile).amount
        + (condition.operator in ("less_than_or_equal", "greater_than"))
        for condition in conditions
        if condition.id in still_open
    }


def bands(edges: Iterable[int]) -> list[Money]:
    """Bands that cover every amount from 0 up, split at each edge."""
    lows = [0, *sorted({edge for edge in edges if edge > 0})]
    return [Money(low, high) for low, high in zip(lows, [*lows[1:], None], strict=True)]


def _conditions(node: Node) -> Iterator[Condition]:
    match node:
        case AllNode():
            children = node.all
        case AnyNode():
            children = node.any
        case NotNode():
            children = [node.child]
        case ConditionNode():
            yield node.condition
            return
        case _:
            return
    for child in children:
        yield from _conditions(child)
