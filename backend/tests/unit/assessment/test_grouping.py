"""Which group a result belongs in, and what the student is asked."""

import pytest

from app.assessment.schemas import Group
from app.assessment.service import choose_group, questions_to_ask
from app.eligibility.truth import Truth

T, F, U = Truth.TRUE, Truth.FALSE, Truth.UNKNOWN


@pytest.mark.parametrize(
    ("result", "discretionary", "has_questions", "group"),
    [
        (T, False, False, Group.LIKELY),
        (T, True, False, Group.POTENTIAL),
        (U, False, True, Group.MORE_INFORMATION),
        (U, True, True, Group.MORE_INFORMATION),
        (U, False, False, Group.POTENTIAL),
        (U, True, False, Group.POTENTIAL),
        (F, False, False, Group.NOT_MATCHED),
        (F, True, False, Group.NOT_MATCHED),
    ],
)
def test_the_group(result: Truth, discretionary: bool, has_questions: bool, group: Group) -> None:
    chosen = choose_group(result, discretionary=discretionary, has_questions=has_questions)
    assert chosen is group


def test_a_college_fact_is_never_asked_for() -> None:
    unanswered = ("college_in_saf", "study_mode", "institution_publicly_funded")
    assert questions_to_ask(unanswered, college_known=False) == ["college", "study_mode"]
    assert questions_to_ask(unanswered, college_known=True) == ["study_mode"]
