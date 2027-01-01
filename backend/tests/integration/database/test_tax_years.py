"""In January a tax scheme has two records: last year's, to claim back now, and this year's."""

from collections.abc import Iterator
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.profile.fields import TAX_YEAR
from scripts.load_research import load, read_research
from tests.integration.database.conftest import BACKEND, client_for, migrate, new_database

SCHEME = "SCH-ROI-RTC"
NEXT = str(int(TAX_YEAR) + 1)


@pytest.fixture(scope="module")
def website() -> Iterator[TestClient]:
    research = read_research(BACKEND.parent / "research")
    (record,) = [
        version
        for version in research.rows["scheme_versions"]
        if (version["scheme_id"], version["year"]) == (SCHEME, NEXT)
    ]
    record |= {
        "verification_status": "verified",
        "verified_by": "claude",
        "verified_on": date(2027, 1, 2),
    }
    with new_database() as engine:
        with engine.begin() as connection:
            migrate(connection, "head")
            load(connection, research)
        yield from client_for(engine, preview=True)


def test_answers_about_one_tax_year_are_never_judged_against_another(website: TestClient) -> None:
    reply = website.post("/api/v1/eligibility/evaluate", json={"rent_payer": "student"}).json()
    found = [result for result in reply["results"] if result["scheme_id"] == SCHEME]
    assert {result["year"] for result in found} == {TAX_YEAR}
    assert [result["claimant"] for result in found].count("student") == 1


def test_the_other_year_is_on_the_schemes_page_after_the_one_we_ask_about(
    website: TestClient,
) -> None:
    (listed,) = [s for s in website.get("/api/v1/schemes").json() if s["id"] == SCHEME]
    assert listed["years"] == [TAX_YEAR, NEXT]
    page = website.get(f"/api/v1/schemes/{SCHEME}").json()
    assert [version["year"] for version in page["versions"]] == [TAX_YEAR, NEXT]
    assert listed["amounts"] == page["versions"][0]["amounts"]
