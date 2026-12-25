"""Browse the schemes."""

from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentSettings, ReadOnlySession, Today
from app.core.vocabulary import Category, Jurisdiction
from app.schemes import service
from app.schemes.schemas import SchemeDetail, SchemeSummary

router = APIRouter(prefix="/schemes", tags=["schemes"])


@router.get("")
def list_schemes(
    session: ReadOnlySession,
    settings: CurrentSettings,
    jurisdiction: Jurisdiction | None = None,
    category: Category | None = None,
) -> list[SchemeSummary]:
    """Every published scheme, by name."""
    return service.list_schemes(
        session, preview=settings.preview_verified, jurisdiction=jurisdiction, category=category
    )


@router.get("/{scheme_id}", responses={404: {"description": "No published scheme has this id"}})
def read_scheme(
    scheme_id: str, session: ReadOnlySession, settings: CurrentSettings, today: Today
) -> SchemeDetail:
    """One scheme: its amounts, dates, rules in plain English, and the official sources."""
    scheme = service.get_scheme(session, scheme_id, today, preview=settings.preview_verified)
    if scheme is None:
        # The same words for an unpublished scheme, so this doesn't reveal that it exists.
        raise HTTPException(404, "There's no scheme with that id.")
    return scheme
