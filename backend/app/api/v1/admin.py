"""The admin page's data. Read-only, and Caddy asks for a password first (ADR 0002)."""

from fastapi import APIRouter

from app.api.dependencies import ReadOnlySessions
from app.review.schemas import Review
from app.review.service import get_review

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/review")
def read_review(sessions: ReadOnlySessions) -> Review:
    """Every record's status, published or not, and every official page that changed."""
    with sessions() as session:
        return get_review(session)
