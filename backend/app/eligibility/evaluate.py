"""Judge one student's answers against one rule, and say why."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import date
from typing import Literal

from app.eligibility.operators import COMPARING, MATCHING, Answer, Limit
from app.eligibility.rules import (
    AllNode,
    AnyNode,
    Condition,
    ConditionNode,
    Manual,
    ManualNode,
    Node,
    NotNode,
    Requirement,
)
from app.eligibility.truth import Truth, and3, not3, or3

Profile = Mapping[str, Answer]


@dataclass(frozen=True)
class Explanation:
    """One requirement and how it came out. It never holds the student's answer."""

    id: str
    kind: Literal["condition", "check", "exception"]
    result: Truth
    could_matter: bool  # still open, and so is every group above it
    missing: tuple[str, ...]  # the fields that would settle it
    plain_english: str
    basis: str
    source: str
    locator: str
    quote: str


@dataclass(frozen=True)
class Evaluation:
    result: Truth
    explanations: tuple[Explanation, ...]  # every requirement, in the rule's order
    unanswered: tuple[str, ...]  # fields whose answer could still change the result
    manual_checks: tuple[Explanation, ...]  # checks by someone else that could still change it
    needs_exception: bool  # without an exception, the answer would be no


@dataclass(frozen=True)
class _Judged:
    """A node with its result. The tree keeps its shape, so we can walk down it again."""

    result: Truth
    children: tuple["_Judged", ...] = ()
    requirement: Requirement | None = None
    missing: tuple[str, ...] = ()


def evaluate(profile: Profile, rule: Node, as_of: date) -> Evaluation:
    """A pure function: the same inputs always give the same result.

    `profile` holds only the questions that were answered. `as_of` is the day to judge by. No
    operator uses it yet, but a rule about dates must never read the clock.
    """
    judged = _judge(rule, profile)
    explanations = tuple(_explain(judged))
    still_open = [explanation for explanation in explanations if explanation.could_matter]
    unanswered = [name for explanation in still_open for name in explanation.missing]
    no_exceptions = _judge(rule, profile, exceptions=Truth.FALSE).result
    return Evaluation(
        result=judged.result,
        explanations=explanations,
        unanswered=tuple(dict.fromkeys(unanswered)),  # each field once, in the rule's order
        manual_checks=tuple(e for e in still_open if e.kind != "condition"),
        needs_exception=judged.result is Truth.UNKNOWN and no_exceptions is Truth.FALSE,
    )


def _judge(node: Node, profile: Profile, exceptions: Truth = Truth.UNKNOWN) -> _Judged:
    """Work upwards from the leaves. Every node is judged, even once the result is settled.

    An exception is UNKNOWN like any manual check. `evaluate` also asks "what if none applies?".
    """
    match node:
        case AllNode():
            children = tuple(_judge(child, profile, exceptions) for child in node.all)
            return _Judged(and3(*(child.result for child in children)), children)
        case AnyNode():
            children = tuple(_judge(child, profile, exceptions) for child in node.any)
            return _Judged(or3(*(child.result for child in children)), children)
        case NotNode():
            child = _judge(node.child, profile, exceptions)
            return _Judged(not3(child.result), (child,))
        case ManualNode():
            result = exceptions if node.manual.kind == "exception" else Truth.UNKNOWN
            return _Judged(result, requirement=node.manual)
        case ConditionNode():
            result, missing = _check(node.condition, profile)
            return _Judged(result, requirement=node.condition, missing=missing)
        case _:
            raise TypeError("not a rule node: use parse_rule first")


def _check(condition: Condition, profile: Profile) -> tuple[Truth, tuple[str, ...]]:
    """The condition's result and, if it's UNKNOWN, the fields that could settle it."""
    name, operator = condition.field, condition.operator
    increase = condition.increase
    raises_limit = (increase.for_each,) if increase and increase.for_each not in profile else ()
    if name not in profile:
        return Truth.UNKNOWN, (name, *raises_limit)
    if operator in MATCHING:
        return MATCHING[operator](profile[name], condition.value), ()
    result = COMPARING[operator](profile[name], limit_for(condition, profile))
    if result is not Truth.UNKNOWN:
        return result, ()
    # Either the limit isn't known yet, or the income band straddles it and a closer figure helps.
    return result, raises_limit or (name,)


def limit_for(condition: Condition, profile: Profile) -> Limit:
    """The number to compare with, raised for each other student in the household, say."""
    increase = condition.increase
    if increase is None:
        return Limit(condition.value)
    if increase.for_each not in profile:
        return Limit(condition.value, is_minimum=True)
    count = profile[increase.for_each]
    if type(count) is not int or count < 0:
        raise TypeError("a limit can only grow with a whole number of 0 or more")
    return Limit(condition.value + increase.amount * count)


def _explain(judged: _Judged, *, could_matter: bool = True) -> Iterator[Explanation]:
    """Walk down to every leaf. One could still matter if it and every node above are UNKNOWN."""
    could_matter = could_matter and judged.result is Truth.UNKNOWN
    for child in judged.children:
        yield from _explain(child, could_matter=could_matter)
    asked = judged.requirement
    if asked:
        yield Explanation(
            id=asked.id,
            kind=asked.kind if isinstance(asked, Manual) else "condition",
            result=judged.result,
            could_matter=could_matter,
            missing=judged.missing,
            plain_english=asked.plain_english,
            basis=asked.basis,
            source=asked.source,
            locator=asked.locator,
            quote=asked.quote,
        )
