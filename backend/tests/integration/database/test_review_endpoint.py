"""GET /api/v1/admin/review: every record, published or not, and every page that changed."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from scripts.load_research import load, read_research
from scripts.validate_research import split_name
from tests.integration.database.conftest import (
    ARCHIVED,
    BACKEND,
    PUBLISHED,
    client_for,
    migrate,
    new_database,
)

URL = "/api/v1/admin/review"
CHANGED = "SRC-SUSI-THRESH"


def review(client: TestClient) -> dict:
    response = client.get(URL)
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture(scope="module")
def database_with_a_page_under_review() -> Iterator[Engine]:
    research = read_research(BACKEND.parent / "research")
    checks = [row for row in research.rows["source_checks"] if row["source_id"] == CHANGED]
    max(checks, key=lambda row: row["checked_on"])["change"] = "under_review"
    with new_database() as engine:
        with engine.begin() as connection:
            migrate(connection, "head")
        with engine.begin() as connection:
            load(connection, research)
        yield engine


def test_every_record_is_there_whatever_its_status(client: TestClient) -> None:
    records = review(client)["records"]
    versions = list((BACKEND.parent / "research/schemes").glob("*/2*.yaml"))
    assert {(r["scheme_id"].lower(), r["year"]) for r in records} == {
        (path.parent.name, split_name(path)[0]) for path in versions
    }
    status = {(r["scheme_id"], r["publication_status"]) for r in records}
    assert {scheme for scheme, published in status if published == "published"} == PUBLISHED
    assert (ARCHIVED, "archived") in status


def test_a_record_that_is_not_verified_comes_first(client: TestClient) -> None:
    records = review(client)["records"]
    needed = [r["needs_attention"] for r in records]
    assert needed == sorted(needed, reverse=True)
    for record in records:
        verified = record["verification_status"] == "verified"
        assert record["needs_attention"] is not verified  # no real page is under review
        assert (record["verified_by"] is not None) == verified
        assert record["sources"] > 0
        assert record["oldest_check"] is not None


def test_a_page_under_review_puts_every_scheme_that_cites_it_on_the_list(
    database_with_a_page_under_review: Engine,
) -> None:
    for client in client_for(database_with_a_page_under_review, preview=False):
        found = review(client)
    with database_with_a_page_under_review.connect() as connection:
        citing = set(
            connection.scalars(
                text("SELECT DISTINCT scheme_id FROM evidence WHERE source_id = :id"),
                {"id": CHANGED},
            )
        )
    assert len(citing) > 1
    affected = [r for r in found["records"] if r["under_review"]]
    assert {r["scheme_id"] for r in affected} == citing
    assert all(r["under_review"] == [CHANGED] and r["needs_attention"] for r in affected)
    [change] = [c for c in found["changes"] if c["change"] == "under_review"]
    assert (change["source_id"], set(change["schemes"])) == (CHANGED, citing)
    assert change["checked_before"] < change["checked_on"]


def test_changed_pages_are_listed_newest_first(client: TestClient) -> None:
    changes = review(client)["changes"]
    dates = [change["checked_on"] for change in changes]
    assert dates == sorted(dates, reverse=True) != []
    assert all(change["checked_before"] <= change["checked_on"] for change in changes)


def test_it_can_only_be_read(client: TestClient) -> None:
    for send in (client.post, client.put, client.patch, client.delete):
        assert send(URL).status_code == 405
