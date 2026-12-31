"""What GrantEd knows about a college, as answers a rule can use."""

from collections.abc import Mapping
from types import MappingProxyType

from sqlalchemy.orm import Session

from app.core.memory import recall
from app.core.vocabulary import Participation
from app.institutions import repository
from app.institutions.models import Institution

# The choices of the `college` question. "other" isn't here: nothing is recorded about it.
COLLEGES = {
    "dcu": "INST-ROI-DCU",
    "maynooth": "INST-ROI-MU",
    "qub": "INST-NI-QUB",
    "tcd": "INST-ROI-TCD",
    "tudublin": "INST-ROI-TUDUBLIN",
    "ucd": "INST-ROI-UCD",
}
TAKES_PART = {
    "college_in_saf": "SCH-ROI-SAF",
    "college_in_1916": "SCH-ROI-1916",
    "college_in_fsd": "SCH-ROI-FSD",
}


def college_facts(session: Session, college: str | None) -> Mapping[str, bool | str]:
    """The facts we hold for this college. One we don't hold is left out, so it stays UNKNOWN.

    Every college is read and the right one picked here. That way the student's answer never
    appears in a query, so a database log can't hold it.
    """
    facts = recall(session, "college facts", lambda: _find_facts(session))
    return facts.get(college or "", MappingProxyType({}))


def _find_facts(session: Session) -> dict[str, Mapping[str, bool | str]]:
    institutions = {row.id: row for row in repository.list_institutions(session)}
    participation = {
        (row.institution_id, row.scheme_id): row.participates
        for row in repository.list_participation(session)
    }
    return {
        college: MappingProxyType(_describe(institutions[id_], participation))
        for college, id_ in COLLEGES.items()
        if id_ in institutions
    }


def _describe(
    institution: Institution, participation: dict[tuple[str, str], str]
) -> dict[str, bool | str]:
    # Where the college is. Nobody who picked a college is asked, and this wins if they said both.
    facts: dict[str, bool | str] = {"study_jurisdiction": institution.jurisdiction}
    if institution.publicly_funded is not None:
        facts["institution_publicly_funded"] = institution.publicly_funded
    for field, scheme_id in TAKES_PART.items():
        answer = participation.get((institution.id, scheme_id), Participation.UNKNOWN)
        if answer != Participation.UNKNOWN:
            facts[field] = answer == Participation.YES
    return facts


def money_page(session: Session, college: str | None) -> tuple[str, str] | None:
    """The college's name and its own page about money, if we hold one. Read as above."""
    pages = recall(session, "money pages", lambda: _find_money_pages(session))
    return pages.get(college or "")


def _find_money_pages(session: Session) -> dict[str, tuple[str, str]]:
    names = repository.get_organisation_names(session)
    colleges = {id_: college for college, id_ in COLLEGES.items()}
    return {
        colleges[row.id]: (names[row.organisation_id], row.money_page)
        for row in repository.list_institutions(session)
        if row.id in colleges and row.money_page is not None
    }
