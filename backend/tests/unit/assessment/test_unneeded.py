"""Which earlier answers no longer apply. The fast way must agree with the obvious one."""

import random
from datetime import date
from pathlib import Path

import pytest
import yaml

from app.assessment import questions
from app.assessment.questions import find_unneeded
from app.assessment.service import questions_to_ask
from app.eligibility.evaluate import evaluate
from app.eligibility.operators import Money
from app.eligibility.rules import Node, parse_rule
from app.profile.fields import COLLEGE_FACTS, FIELDS
from app.profile.questionnaire import ORDER

SCHEMES = Path(__file__).resolve().parents[4] / "research" / "schemes"
RULES = [
    parse_rule(rule["rule"])
    for path in sorted(SCHEMES.glob("*/*.yaml"))
    if path.name != "scheme.yaml"
    for rule in yaml.safe_load(path.read_text(encoding="utf-8"))["rules"]
]
AS_OF = date(2026, 12, 29)


def obvious_way(answers: dict, facts: dict, rules: list[Node]) -> list[str]:
    """Ask every question again in order, judging every rule each time."""
    kept: dict = {}
    unneeded = []
    for name in ORDER:
        if name not in answers:
            continue
        asked = {
            field
            for rule in rules
            for field in questions_to_ask(
                evaluate(kept, rule, AS_OF).unanswered, college_known="college" in kept
            )
        }
        if name not in asked:
            unneeded.append(name)
            continue
        kept[name] = answers[name]
        if name == "college":
            kept.update(facts)
    return unneeded


def answer(name: str, chance: random.Random) -> object:
    field = FIELDS[name]
    if field.kind == "money":
        low = chance.choice([0, 1_000, 30_000, 70_000, 150_000])
        return Money(low, low + chance.choice([1, 40_000]))
    if field.kind == "integer":
        return chance.randint(field.lowest, 8)
    return chance.choice(field.choices or [True, False])


def student(chance: random.Random) -> tuple[dict, dict]:
    """Answers to some of the questions, and some of the facts about their college."""
    share = chance.random()
    answers = {name: answer(name, chance) for name in ORDER if chance.random() < share}
    facts = {}
    if answers.get("college", "other") != "other":
        facts = {name: chance.random() < 0.5 for name in COLLEGE_FACTS if chance.random() < 0.8}
        facts["study_jurisdiction"] = "NI" if answers["college"] == "qub" else "ROI"
    return answers, facts


@pytest.mark.parametrize("seed", range(60))
def test_it_agrees_with_judging_every_rule_each_time(seed: int) -> None:
    answers, facts = student(random.Random(seed))
    assert find_unneeded(answers, facts, RULES) == obvious_way(answers, facts, RULES)


def test_a_full_set_of_answers_is_not_slow(monkeypatch: pytest.MonkeyPatch) -> None:
    """It counts the work, because a time limit would fail on a busy computer.

    Judging every rule after every answer was more than 750 times for one request, so a few people
    could have stalled the site.
    """
    judged = 0
    real = questions.open_fields

    def counted(*arguments: object) -> set[str]:
        nonlocal judged
        judged += 1
        return real(*arguments)

    monkeypatch.setattr(questions, "open_fields", counted)
    chance = random.Random(1)
    find_unneeded({name: answer(name, chance) for name in ORDER}, {}, RULES)
    assert len(RULES) < judged < 10 * len(RULES)
