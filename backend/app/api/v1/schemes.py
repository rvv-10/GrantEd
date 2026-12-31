"""Browse the schemes."""

from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentSettings, ReadOnlySessions, Today
from app.core.vocabulary import Category, Jurisdiction
from app.schemes import service
from app.schemes.schemas import ListedScheme, SchemeDetail

router = APIRouter(prefix="/schemes", tags=["schemes"])


@router.get("")
def list_schemes(
    sessions: ReadOnlySessions,
    settings: CurrentSettings,
    today: Today,
    jurisdiction: Jurisdiction | None = None,
    category: Category | None = None,
) -> list[ListedScheme]:
    """Every published scheme, by name."""
    with sessions() as session:
        return service.list_schemes(
            session,
            today,
            preview=settings.preview_verified,
            jurisdiction=jurisdiction,
            category=category,
        )


@router.get("/{scheme_id}", responses={404: {"description": "No published scheme has this id"}})
def read_scheme(
    scheme_id: str, sessions: ReadOnlySessions, settings: CurrentSettings, today: Today
) -> SchemeDetail:
    """One scheme: its amounts, dates, rules in plain English, and the official sources."""
    with sessions() as session:
        scheme = service.get_scheme(session, scheme_id, today, preview=settings.preview_verified)
    if scheme is None:
        # The same words for an unpublished scheme, so this doesn't reveal that it exists.
        raise HTTPException(404, "There's no scheme with that id.")
    return scheme
