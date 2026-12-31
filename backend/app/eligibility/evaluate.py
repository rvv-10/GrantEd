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
    Quote,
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
    note: str | None = None  # something more a student should know, and where it comes from
    note_source: Quote | None = None


@dataclass(frozen=True)
class Outcome:
    """How one node came out. The nodes keep the shape of the rule."""

    result: Truth
    missing: tuple[str, ...]  # fields whose answer could still change this node
    items: tuple["Outcome", ...] = ()


@dataclass(frozen=True)
class Evaluation:
    result: Truth
    outcome: Outcome  # the whole rule, node by node
    explanations: tuple[Explanation, ...]  # every requirement, in the rule's order
    unanswered: tuple[str, ...]  # fields whose answer could still change the result
    manual_checks: tuple[Explanation, ...]  # checks by someone else that could still change it
    needs_exception: bool  # without an exception, the answer would be no
    met: tuple[Explanation, ...]  # conditions that hold, and that the result rests on
    unmet: tuple[Explanation, ...]  # conditions behind a no, or behind needing an exception


@dataclass(frozen=True)
class _Judged:
    """A node with its result. The tree keeps its shape, so we can walk down it again."""

    result: Truth
    kind: Literal["all", "any", "not", "leaf"] = "leaf"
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
    behind = behind_no = _conditions_behind(judged)
    needs_exception = False
    if judged.result is Truth.UNKNOWN:  # a settled answer can't wait for an exception
        no_exceptions = _judge(rule, profile, exceptions=Truth.FALSE)
        needs_exception = no_exceptions.result is Truth.FALSE
        if needs_exception:
            behind_no = _conditions_behind(no_exceptions)
    return Evaluation(
        result=judged.result,
        outcome=_outline(judged),
        explanations=explanations,
        unanswered=tuple(dict.fromkeys(unanswered)),  # each field once, in the rule's order
        manual_checks=tuple(e for e in still_open if e.kind != "condition"),
        needs_exception=needs_exception,
        met=tuple(e for e in explanations if e.id in behind and e.result is Truth.TRUE),
        unmet=tuple(e for e in explanations if e.id in behind_no and e.result is Truth.FALSE),
    )


def open_fields(profile: Profile, rule: Node) -> set[str]:
    """`evaluate(...).unanswered` without the explanations, for when that's all we need."""
    return set(_missing(_judge(rule, profile)))


def _missing(judged: _Judged) -> Iterator[str]:
    """Only through UNKNOWN nodes: a settled node has nothing under it that could still matter."""
    if judged.result is Truth.UNKNOWN:
        yield from judged.missing
        for child in judged.children:
            yield from _missing(child)


def _outline(judged: _Judged) -> Outcome:
    missing = tuple(dict.fromkeys(_missing(judged)))
    return Outcome(judged.result, missing, tuple(map(_outline, judged.children)))


def fields_used(rule: Node) -> set[str]:
    """Every field this rule reads. No other answer can change how it comes out."""
    match rule:
        case AllNode():
            return set().union(*map(fields_used, rule.all))
        case AnyNode():
            return set().union(*map(fields_used, rule.any))
        case NotNode():
            return fields_used(rule.child)
        case ConditionNode():
            increase = rule.condition.increase
            return {rule.condition.field} | ({increase.for_each} if increase else set())
        case _:
            return set()


def _judge(node: Node, profile: Profile, exceptions: Truth = Truth.UNKNOWN) -> _Judged:
    """Work upwards from the leaves. Every node is judged, even once the result is settled.

    An exception is UNKNOWN like any manual check. `evaluate` also asks "what if none applies?".
    """
    match node:
        case AllNode():
            children = tuple(_judge(child, profile, exceptions) for child in node.all)
            return _Judged(and3(*(child.result for child in children)), "all", children)
        case AnyNode():
            children = tuple(_judge(child, profile, exceptions) for child in node.any)
            return _Judged(or3(*(child.result for child in children)), "any", children)
        case NotNode():
            child = _judge(node.child, profile, exceptions)
            return _Judged(not3(child.result), "not", (child,))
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


def _conditions_behind(judged: _Judged) -> set[str]:
    """The ids of the conditions that explain this result, and none that don't.

    With no children, "4 or more children and an income under €131,520" is false, but that isn't
    why anything happened if the income is under the basic limit. When every way in fails, the
    closest one is the most useful to name: the one with the fewest conditions unmet, then the
    fewest still open. A student with one child who gave an income band fails only "4 or more
    children", and whether they're under that family's limit is open, so the basic limit is closer.
    If several are equally close, all are named, except a higher limit for other people.
    """
    if judged.requirement:
        return set() if isinstance(judged.requirement, Manual) else {judged.requirement.id}
    if judged.kind == "any" and judged.result is Truth.FALSE:
        ways_in = [
            ((len(behind), _still_open(way)), way)
            for way in judged.children
            if (behind := _conditions_behind(way))
        ]
        closest = min((distance for distance, _ in ways_in), default=None)
        tied = [way for distance, way in ways_in if distance == closest]
        theirs = [way for way in tied if not _is_a_higher_limit_for_others(way, tied)]
        return set().union(*map(_conditions_behind, theirs or tied))
    match judged.kind, judged.result:
        case "all", Truth.FALSE:
            matters = {Truth.FALSE}
        case "any", Truth.TRUE:
            matters = {Truth.TRUE}
        case "not", _:
            matters = set(Truth)
        case _:
            matters = {Truth.TRUE, Truth.UNKNOWN}
    children = [child for child in judged.children if child.result in matters]
    return set().union(*map(_conditions_behind, children))


def _is_a_higher_limit_for_others(way: _Judged, tied: list[_Judged]) -> bool:
    """Is this way in only a higher limit, for a group the student isn't in?

    SUSI has a basic income limit, and a higher one for 8 children. A family with one child that's
    over the basic limit fails the second way too, but only for not having 8 children. Naming that
    would be odd: their income is what stands in the way.
    """
    behind = _conditions_behind(way)
    met = [limit for limit in _upper_limits(way) if limit.id not in behind]
    failed = [
        limit
        for other in tied
        for limit in _upper_limits(other)
        if limit.id in _conditions_behind(other)
    ]
    return any(a.field == b.field and a.value > b.value for a in met for b in failed)


def _upper_limits(judged: _Judged) -> Iterator[Condition]:
    asked = judged.requirement
    if isinstance(asked, Condition) and asked.operator in ("less_than", "less_than_or_equal"):
        yield asked
    for child in judged.children:
        yield from _upper_limits(child)


def _still_open(judged: _Judged) -> int:
    """How many requirements under here, conditions and checks, are UNKNOWN."""
    if judged.requirement:
        return int(judged.result is Truth.UNKNOWN)
    return sum(map(_still_open, judged.children))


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
            note=asked.note,
            note_source=asked.note_source,
        )
