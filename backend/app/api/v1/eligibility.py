"""Answers in, explained results out."""

from fastapi import APIRouter

from app.api.dependencies import CurrentSettings, ReadOnlySession, Today
from app.assessment.questions import find_questions
from app.assessment.schemas import Assessment, NextQuestions
from app.assessment.service import assess
from app.profile.schemas import Answers

router = APIRouter(prefix="/eligibility", tags=["eligibility"])


@router.post("/evaluate")
def evaluate_answers(
    answers: Answers, session: ReadOnlySession, settings: CurrentSettings, today: Today
) -> Assessment:
    """Check a student's answers against every published scheme. Nothing is stored.

    It's a POST although it changes nothing, because a GET would put the answers in the address,
    where browsers and servers keep them.
    """
    return assess(session, answers.as_profile(), today, preview=settings.preview_verified)


@router.post("/questions")
def list_questions(
    answers: Answers, session: ReadOnlySession, settings: CurrentSettings, today: Today
) -> NextQuestions:
    """The questions still worth asking. The list gets shorter as they're answered.

    Send the answers so far, or `{}` to start. Nothing is stored. A skipped question stays in the
    list, because the answers don't say that it was skipped.
    """
    return find_questions(session, answers.as_profile(), today, preview=settings.preview_verified)
