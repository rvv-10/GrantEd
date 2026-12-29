"""What the admin page shows. It has no amounts or rules, so it can't pass for a student's page."""

from datetime import date

from pydantic import BaseModel, Field

from app.core.vocabulary import CheckChange, Checker, PublicationStatus, VerificationStatus


class Record(BaseModel):
    """One scheme in one year, whatever its status."""

    scheme_id: str
    name: str
    provider: str
    year: str
    verification_status: VerificationStatus
    publication_status: PublicationStatus
    verified_on: date | None
    verified_by: Checker | None
    published_on: date | None
    sources: int = Field(description="How many official pages it cites")
    oldest_check: date | None = Field(
        description="When its pages were last read, going by the one read longest ago"
    )
    under_review: list[str] = Field(
        description="Pages it cites that changed, and nobody has decided yet what that means"
    )
    needs_attention: bool = Field(description="Not verified, or a page it cites is under review")


class PageChange(BaseModel):
    """An official page that was different from the time before."""

    source_id: str
    title: str
    url: str
    checked_on: date
    checked_before: date | None
    change: CheckChange
    schemes: list[str] = Field(description="Ids of the schemes that cite it")


class Review(BaseModel):
    records: list[Record] = Field(description="Those that need attention first, then by name")
    changes: list[PageChange] = Field(description="Newest first")
