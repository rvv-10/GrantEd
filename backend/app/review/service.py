"""What still needs a person's attention, worked out from the records (ADR 0007). Nothing here is
stored, and nothing can be changed: a decision is made in `research/`, through a pull request.
"""

from collections import defaultdict

from sqlalchemy.orm import Session

from app.core.vocabulary import CheckChange, VerificationStatus
from app.institutions.repository import get_organisation_names
from app.review import repository
from app.review.schemas import PageChange, Record, Review
from app.schemes.models import Scheme, SchemeVersion
from app.sources.models import SourceCheck


def get_review(session: Session) -> Review:
    cited: dict[tuple[str, int | None], set[str]] = defaultdict(set)
    cited_by: dict[str, set[str]] = defaultdict(set)
    for scheme_id, version_id, source_id in repository.list_citations(session):
        cited[scheme_id, version_id].add(source_id)
        cited_by[source_id].add(scheme_id)

    last_check: dict[str, SourceCheck] = {}
    changes = []
    for source, check in repository.list_checks(session):
        before = last_check.get(source.id)
        last_check[source.id] = check
        if check.change is not None:
            changes.append(
                PageChange(
                    source_id=source.id,
                    title=source.title,
                    url=source.url,
                    checked_on=check.checked_on,
                    checked_before=before.checked_on if before else None,
                    change=check.change,
                    schemes=sorted(cited_by[source.id]),
                )
            )

    providers = get_organisation_names(session)
    records = [
        _describe(
            scheme,
            version,
            provider=providers[scheme.organisation_id],
            # What it says about this year, and what it says about every year.
            sources=cited[scheme.id, version.id] | cited[scheme.id, None],
            last_check=last_check,
        )
        for scheme, version in repository.list_every_version(session)
    ]
    # Sorting keeps the order of equal items, so each half stays in order of name.
    records.sort(key=lambda record: not record.needs_attention)
    return Review(records=records, changes=changes[::-1])


def _describe(
    scheme: Scheme,
    version: SchemeVersion,
    *,
    provider: str,
    sources: set[str],
    last_check: dict[str, SourceCheck],
) -> Record:
    checks = {source: last_check[source] for source in sources if source in last_check}
    under_review = sorted(
        source for source, check in checks.items() if check.change == CheckChange.UNDER_REVIEW
    )
    return Record(
        scheme_id=scheme.id,
        name=scheme.name,
        provider=provider,
        year=version.year,
        verification_status=version.verification_status,
        publication_status=version.publication_status,
        verified_on=version.verified_on,
        verified_by=version.verified_by,
        published_on=version.published_on,
        sources=len(sources),
        oldest_check=min((check.checked_on for check in checks.values()), default=None),
        under_review=under_review,
        needs_attention=bool(under_review)
        or version.verification_status != VerificationStatus.VERIFIED,
    )
