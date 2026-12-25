"""Which questions are still worth asking. The engine decides, so nothing is asked without a reason.

A student who says they don't rent is never asked about their landlord, and nobody wrote a rule for
that here: the engine reports only the questions whose answers could still change a result.
"""

from collections.abc import Iterable
from datetime import date

from sqlalchemy.orm import Session

from app.assessment.schemas import Choice, NextQuestions, Question
from app.assessment.service import judge, questions_to_ask
from app.eligibility.bands import bands, edges
from app.eligibility.evaluate import Evaluation, Profile, evaluate
from app.eligibility.operators import Money
from app.eligibility.rules import Node
from app.institutions.service import college_facts
from app.profile.fields import FIELDS
from app.profile.questionnaire import LABELS, ORDER, SENSITIVE, TOPIC_OF, words
from app.profile.schemas import MoneyBand


def find_questions(
    session: Session, answers: Profile, as_of: date, *, preview: bool
) -> NextQuestions:
    profile, judged = judge(session, answers, as_of, preview=preview)
    needed = still_needed((found for *_, found in judged), college_known="college" in answers)
    rules = [rule for *_, rule, _ in judged]
    questions = []
    for name in ORDER:
        if name in needed:
            splits = set()
            if FIELDS[name].kind == "money":
                splits = {edge for rule in rules for edge in edges(profile, rule, name, as_of)}
            questions.append(write_question(name, splits))
    facts = college_facts(session, answers.get("college"))
    return NextQuestions(questions=questions, unneeded=find_unneeded(answers, facts, rules, as_of))


def still_needed(judged: Iterable[Evaluation], *, college_known: bool) -> set[str]:
    return {
        name
        for found in judged
        for name in questions_to_ask(found.unanswered, college_known=college_known)
    }


def find_unneeded(answers: Profile, facts: Profile, rules: list[Node], as_of: date) -> list[str]:
    """Answers to questions that wouldn't be asked now, because an earlier answer has changed.

    It asks the questions again in order. Someone who goes back and says they don't rent shouldn't
    see their old answer about a landlord.
    """
    kept: dict = {}
    unneeded = []
    for name in ORDER:
        if name not in answers:
            continue
        judged = (evaluate(kept, rule, as_of) for rule in rules)
        if name not in still_needed(judged, college_known="college" in kept):
            unneeded.append(name)
            continue
        kept[name] = answers[name]
        if name == "college":
            kept.update(facts)
    return unneeded


def write_question(name: str, splits: set[int]) -> Question:
    field = FIELDS[name]
    question, hint = words(name)
    choices = []
    if field.kind == "enum":
        choices = [Choice(value=value, label=LABELS[name][value]) for value in field.choices]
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
    )


def write_band(band: Money, symbol: str) -> str:
    """Whole amounts, so "less than 58,470" ends at 58,469 and no figure is in two bands."""
    if band.high is None:
        return f"{symbol}{band.low:,} or more"
    if band.low == 0:
        return f"Less than {symbol}{band.high:,}"
    return f"{symbol}{band.low:,} to {symbol}{band.high - 1:,}"
