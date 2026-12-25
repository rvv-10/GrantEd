"""POST /api/v1/eligibility/evaluate, against the real research in a real database."""

import logging
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, event, insert
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.core.settings import Environment, Settings
from app.institutions.models import Organisation
from app.main import create_app
from scripts.load_research import load, read_research
from tests.integration.database.conftest import migrate, new_database
from tests.integration.database.test_load_research import contents

RESEARCH = Path(__file__).resolve().parents[4] / "research"
URL = "/api/v1/eligibility/evaluate"
# The real records aren't published. These tests publish a few in their own database.
PUBLISHED = {"SCH-ROI-SAF", "SCH-ROI-SUSI-FEE", "SCH-ROI-UCD-CNF", "SCH-NI-SCL"}
STUDENT = {
    "college": "ucd",
    "study_jurisdiction": "ROI",
    "study_level": "undergraduate",
    "study_mode": "full_time",
    "is_first_year": True,
    "ordinary_residence": "ROI",
    "citizenship": "irish",
    "residence_last_5_years": "roi",
    "household_income_eur": {"low": 41357, "high": 41358},
    "course_length_years": 4,
    "course_nfq_level": 8,
    "fee_status": "free_fees",
    "course_above_highest_award": True,
}


@pytest.fixture(scope="module")
def database() -> Iterator[Engine]:
    research = read_research(RESEARCH)
    for version in research.rows["scheme_versions"]:
        chosen = version["scheme_id"] in PUBLISHED
        version["publication_status"] = "published" if chosen else "unpublished"
        version["published_on"] = date(2027, 1, 20) if chosen else None
        if version["scheme_id"] == "SCH-NI-SCL":
            version["publication_status"] = "archived"
    with new_database() as engine:
        with engine.begin() as connection:
            migrate(connection, "head")
        with engine.begin() as connection:
            load(connection, research)
        yield engine


def client_for(database: Engine, *, preview: bool = False) -> Iterator[TestClient]:
    url = database.url.render_as_string(hide_password=False)
    settings = Settings(environment=Environment.TEST, database_url=url, preview_verified=preview)
    with TestClient(create_app(settings)) as client:  # `with` closes the connections at the end
        yield client


@pytest.fixture(scope="module")
def client(database: Engine) -> Iterator[TestClient]:
    yield from client_for(database)


@pytest.fixture(scope="module")
def preview(database: Engine) -> Iterator[TestClient]:
    yield from client_for(database, preview=True)


def assess(client: TestClient, answers: dict) -> dict[str, dict]:
    response = client.post(URL, json=answers)
    assert response.status_code == 200, response.text
    return {result["scheme_id"]: result for result in response.json()["results"]}


def test_only_published_versions_are_used(client: TestClient) -> None:
    results = assess(client, STUDENT)
    assert set(results) == PUBLISHED - {"SCH-NI-SCL"}  # that one is archived
    assert all(result["published"] for result in results.values())


def test_a_preview_adds_verified_versions_and_says_so(preview: TestClient) -> None:
    results = assess(preview, STUDENT)
    assert results["SCH-ROI-SAF"]["published"] is True
    assert results["SCH-ROI-1916"]["published"] is False
    assert "SCH-NI-SCL" not in results


def test_a_student_gets_grouped_and_explained_results(client: TestClient) -> None:
    body = client.post(URL, json=STUDENT).json()
    assert "not an official decision" in body["notice"]
    groups = {result["scheme_id"]: result["group"] for result in body["results"]}
    assert groups == {
        "SCH-ROI-SAF": "potentially_eligible",
        "SCH-ROI-UCD-CNF": "potentially_eligible",
        "SCH-ROI-SUSI-FEE": "more_information_needed",
    }
    assert body["results"][-1]["scheme_id"] == "SCH-ROI-SUSI-FEE"
    fund = next(r for r in body["results"] if r["scheme_id"] == "SCH-ROI-SAF")
    assert (fund["year"], fund["claimant"], fund["questions"]) == ("2026-27", "student", [])
    assert "college_decides" in [check["id"] for check in fund["checks"]]
    reason = next(r for r in fund["reasons"] if r["id"] == "college_takes_part")
    assert reason["result"] == "TRUE"
    assert reason["source"]["url"].startswith("https://hea.ie/")
    assert reason["quote"]


def test_a_missing_answer_is_asked_for_by_name(client: TestClient) -> None:
    grant = assess(client, STUDENT)["SCH-ROI-SUSI-FEE"]
    assert "course_on_susi_approved_list" in grant["questions"]
    assert "citizenship" not in grant["questions"]


def test_an_unknown_college_is_a_check_and_not_a_question(client: TestClient) -> None:
    other = assess(client, {**STUDENT, "college": "other"})["SCH-ROI-SAF"]
    assert other["questions"] == []
    assert "college_takes_part" in [check["id"] for check in other["checks"]]
    nothing = assess(client, {})["SCH-ROI-SAF"]
    assert nothing["group"] == "more_information_needed"
    assert "college" in nothing["questions"]
    assert "college_takes_part" not in [check["id"] for check in nothing["checks"]]


def test_one_no_is_not_matched_and_asks_nothing_more(client: TestClient) -> None:
    result = assess(client, {"college": "qub"})["SCH-ROI-UCD-CNF"]
    assert result["group"] == "not_matched"
    assert (result["questions"], result["checks"]) == ([], [])
    assert "FALSE" in [reason["result"] for reason in result["reasons"]]


def test_a_wrong_answer_is_refused_with_the_reason(client: TestClient) -> None:
    response = client.post(URL, json={**STUDENT, "college": "987654"})
    assert response.status_code == 422
    (problem,) = response.json()["detail"]
    assert problem["field"] == ["body", "college"]
    assert "'ucd', 'qub' or 'other'" in problem["message"]
    assert "987654" not in response.text


# --- Nothing is stored (ADR 0001) -----------------------------------------------------------------


def test_an_assessment_changes_nothing_in_the_database(
    client: TestClient, database: Engine
) -> None:
    with database.connect() as connection:
        before = contents(connection)
    assess(client, STUDENT)
    with database.connect() as connection:
        assert contents(connection) == before


def test_postgresql_itself_refuses_a_write_from_the_api(client: TestClient) -> None:
    row = {"id": "ORG-X", "name": "X", "org_type": "charity", "jurisdiction": "ROI"}
    with (
        Session(client.app.state.engine) as session,
        pytest.raises(DBAPIError, match="read-only transaction"),
    ):
        session.execute(insert(Organisation).values(row))


def test_no_answer_is_sent_to_the_database(client: TestClient) -> None:
    """The queries are the same for every student, so a database log can't tell them apart."""

    def queries_for(answers: dict) -> list[str]:
        sent = []

        def note(_c: object, _k: object, statement: str, values: object, *_: object) -> None:
            sent.append(f"{statement} {values}")

        engine = client.app.state.engine
        event.listen(engine, "before_cursor_execute", note)
        try:
            assess(client, answers)
        finally:
            event.remove(engine, "before_cursor_execute", note)
        return sent

    assert len(queries_for(STUDENT)) == 4
    assert queries_for(STUDENT) == queries_for({"college": "qub"}) == queries_for({})


def test_no_answer_reaches_a_log(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    """Even with every log turned right up."""
    caplog.set_level(logging.DEBUG)
    caplog.set_level(logging.DEBUG, logger="sqlalchemy.engine")
    assess(client, STUDENT)
    text = "\n".join(record.getMessage() for record in caplog.records)
    assert "SELECT" in text and "eligibility.evaluate_answers 200" in text
    assert "41357" not in text and "41358" not in text


def test_answers_cannot_be_sent_in_the_address(client: TestClient) -> None:
    assert client.get(URL, params={"college": "ucd"}).status_code == 405
