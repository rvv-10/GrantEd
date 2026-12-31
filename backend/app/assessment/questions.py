"""Which questions are still worth asking. The engine decides, so nothing is asked without a reason.

A student who says they don't rent is never asked about their landlord, and nobody wrote a rule for
that here: the engine reports only the questions whose answers could still change a result.
"""

from collections import Counter
from datetime import date

from sqlalchemy.orm import Session

from app.assessment.schemas import Choice, NextQuestions, Question, StillPossible
from app.assessment.service import Judged, is_ruled_out, judge, questions_to_ask
from app.core import coverage
from app.eligibility.bands import bands, edges
from app.eligibility.evaluate import Profile, fields_used, open_fields
from app.eligibility.operators import Money
from app.eligibility.rules import Node
from app.institutions.service import college_facts
from app.profile.fields import COLLEGE_FACTS, FIELDS
from app.profile.questionnaire import LABELS, NEEDS_CONSENT, ORDER, SENSITIVE, TOPIC_OF, words
from app.profile.schemas import MoneyBand


def find_questions(
    session: Session, answers: Profile, as_of: date, *, preview: bool
) -> NextQuestions:
    profile, judged = judge(session, answers, as_of, preview=preview)
    needed = {
        name
        for *_, found in judged
        for name in questions_to_ask(found.unanswered, college_known="college" in answers)
    }
    rules = [rule for *_, rule, _ in judged]
    questions = []
    for name in ORDER:
        if name in needed:
            splits = set()
            if FIELDS[name].kind == "money":
                splits = {edge for rule in rules for edge in edges(profile, rule, name, as_of)}
            questions.append(write_question(name, splits))
    facts = college_facts(session, answers.get("college"))
    return NextQuestions(
        questions=questions,
        unneeded=find_unneeded(answers, facts, rules),
        still_possible=count_possible(judged),
    )


def count_possible(judged: list[Judged]) -> list[StillPossible]:
    """A scheme with a rule for a parent too is possible if either rule still is."""
    category = {scheme.id: scheme.category for scheme, *_ in judged}
    possible = {scheme.id for scheme, *_, found in judged if not is_ruled_out(found)}
    total = Counter(category.values())
    left = Counter(category[scheme_id] for scheme_id in possible)
    return [
        StillPossible(category=name, possible=left[name], total=total[name])
        for name in sorted(total)
    ]


def find_unneeded(answers: Profile, facts: Profile, rules: list[Node]) -> list[str]:
    """Answers to questions that wouldn't be asked now, because an earlier answer has changed.

    It asks the questions again in order. Someone who goes back and says they don't rent shouldn't
    see their old answer about a landlord.

    After each answer, only the rules that read it are judged again. Judging all of them each time
    gives the same list, but made this the slowest request by far.
    """
    kept: dict = {}
    unneeded = []
    used = [fields_used(rule) for rule in rules]
    asks = [open_fields(kept, rule) for rule in rules]
    for name in ORDER:
        if name not in answers:
            continue
        waiting = set().union(*asks)
        # A fact about the college is never asked for. The question that leads to it is.
        if name not in waiting and not (name == "college" and waiting & COLLEGE_FACTS):
            unneeded.append(name)
            continue
        new = {name: answers[name], **(facts if name == "college" else {})}
        kept.update(new)
        for number, rule in enumerate(rules):
            if used[number] & new.keys():
                asks[number] = open_fields(kept, rule)
    return unneeded


def write_question(name: str, splits: set[int]) -> Question:
    field = FIELDS[name]
    question, hint = words(name)
    choices = []
    if field.kind == "enum":
        choices = [
            Choice(value=value, label=LABELS[name][value])
            for value in field.choices
            if not (name == "college" and value in coverage.COLLEGES_FOR_LATER)
        ]
    if field.kind == "boolean":
        choices = [Choice(value=True, label="Yes"), Choice(value=False, label="No")]
    if field.kind == "money":
        symbol = "£" if name.endswith("_gbp") else "€"
        choices = [
            Choice(value=MoneyBand(low=band.low, high=band.high), label=write_band(band, symbol))
            for band in bands(splits)
        ]
    is_number = field.kind == "integer"
    return Question(
        name=name,
        topic=TOPIC_OF[name],
        question=question,
        hint=hint,
        choices=choices,
        lowest=field.lowest if is_number else None,
        highest=field.highest if is_number else None,
        sensitive=name in SENSITIVE,
        needs_consent=name in NEEDS_CONSENT,
    )


def write_band(band: Money, symbol: str) -> str:
    """Whole amounts, so "less than 58,470" ends at 58,469 and no figure is in two bands."""
    if band.high is None:
        return f"{symbol}{band.low:,} or more"
    if band.low == 0:
        return f"Less than {symbol}{band.high:,}"
    return f"{symbol}{band.low:,} to {symbol}{band.high - 1:,}"
