"""Answers in, explained results out."""

from datetime import UTC, datetime

from fastapi import APIRouter

from app.api.dependencies import CurrentSettings, ReadOnlySession
from app.assessment.schemas import Assessment
from app.assessment.service import assess
from app.profile.schemas import Answers

router = APIRouter(prefix="/eligibility", tags=["eligibility"])


@router.post("/evaluate")
def evaluate_answers(
    answers: Answers, session: ReadOnlySession, settings: CurrentSettings
) -> Assessment:
    """Check a student's answers against every published scheme. Nothing is stored.

    It's a POST although it changes nothing, because a GET would put the answers in the address,
    where browsers and servers keep them.
    """
    today = datetime.now(UTC).date()
    return assess(session, answers.as_profile(), today, preview=settings.preview_verified)
