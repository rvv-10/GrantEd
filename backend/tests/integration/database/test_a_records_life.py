"""One record's life, from the official page to what a student sees, on a copy of the research.

Every step goes through what a real one would: the validator, the check on published files, the
loader and the API. The prices and pages are made up.
"""

import shutil
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from scripts import check_published, validate_research
from scripts.check_sources import Reply, check
from scripts.load_research import load, read_research
from tests.integration.database.conftest import BACKEND, client_for, migrate, new_database

SCHEME = "SCH-ROI-DCU-EXCEL"
PAGE = "SRC-DCU-EXCEL"
OLD, NEW = "Application Status Open Value €1,000", "Application Status Open Value €1,500"
GO_AHEAD = """publication_status: published
publication:
  published_by: owner
  published_on: 2027-01-20
  recorded_by: claude
  owner_confirmation: Made up for this test.
"""


@pytest.fixture(scope="module")
def database() -> Iterator[Engine]:
    with new_database() as engine:
        with engine.begin() as connection:
            migrate(connection, "head")
        yield engine


@pytest.fixture
def website(database: Engine) -> Iterator[TestClient]:
    yield from client_for(database, preview=False)


@pytest.fixture
def root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    shutil.copytree(BACKEND.parent / "research", tmp_path / "research")
    monkeypatch.setattr(validate_research, "ROOT", tmp_path)
    monkeypatch.setattr(validate_research, "RESEARCH", tmp_path / "research")
    return tmp_path


def edit(path: Path, *changes: tuple[str, str]) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in changes:
        assert old in text, f"{old!r} isn't in {path.name}"
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def mark_page(root: Path, day: date, change: str) -> None:
    path = root / "research" / "sources.yaml"
    register = yaml.safe_load(path.read_text(encoding="utf-8"))
    source = next(s for s in register["sources"] if s["id"] == PAGE)
    seen = {"date": day, "by": "claude", "content_hash": "sha256:new", "change": change}
    source["checks"].append(seen)
    path.write_text(yaml.safe_dump(register, allow_unicode=True), encoding="utf-8")


def release(root: Path, database: Engine) -> None:
    """What a merge does: CI checks the files, then the server loads them."""
    validate_research.errors.clear()
    assert validate_research.main() == 0, validate_research.errors
    with database.begin() as connection:
        load(connection, read_research(root / "research"))


def seen_by_students(website: TestClient) -> dict[str, str]:
    """Each year on the scheme's page, and what the scheme is worth in it."""
    reply = website.get(f"/api/v1/schemes/{SCHEME}")
    if reply.status_code == 404:
        return {}
    return {v["year"]: v["amounts"][0]["amount"] for v in reply.json()["versions"]}


def admin_record(website: TestClient) -> dict:
    records = website.get("/api/v1/admin/review").json()["records"]
    (record,) = [r for r in records if r["scheme_id"] == SCHEME]
    return record


def test_a_changed_page_becomes_a_correction_that_students_see(
    root: Path, database: Engine, website: TestClient
) -> None:
    folder = root / "research" / "schemes" / SCHEME.lower()
    first, second = folder / "2026-27.yaml", folder / "2026-27.2.yaml"

    release(root, database)
    assert seen_by_students(website) == {}  # verified isn't published

    edit(first, ("publication_status: unpublished\n", GO_AHEAD))
    release(root, database)
    assert seen_by_students(website) == {"2026-27": "1000.00"}

    # The page changes, and the daily check says which fact is at risk.
    def fetch(url: str) -> Reply:
        return Reply(404) if url.endswith("robots.txt") else Reply(200, NEW.encode())

    found = check(root / "research", fetch, lambda seconds: None, frozenset({PAGE}))
    assert "sch-roi-dcu-excel/2026-27.yaml: fee discount" in found.quotes_gone[PAGE]

    # Claude is reading it. The published file is frozen, so the admin page is where it shows.
    mark_page(root, date(2027, 1, 21), "under_review")
    release(root, database)
    assert admin_record(website)["needs_attention"]
    assert seen_by_students(website) == {"2026-27": "1000.00"}

    # A correction is drafted. Students see the published record until the new one is ready.
    frozen = first.read_text(encoding="utf-8")
    shutil.copy(first, second)
    edit(
        second,
        (GO_AHEAD, "publication_status: unpublished\nchange_summary: DCU raised the discount.\n"),
        ("amount: 1000", "amount: 1500"),
        (OLD, NEW),
    )
    mark_page(root, date(2027, 1, 22), "facts_changed")
    release(root, database)
    assert seen_by_students(website) == {"2026-27": "1000.00"}

    # Published: the old file is archived in the same change, and its words stay in Git.
    edit(second, ("publication_status: unpublished\n", GO_AHEAD))
    edit(first, ("publication_status: published", "publication_status: archived"))
    assert check_published.problem(frozen, first.read_text(encoding="utf-8")) is None
    release(root, database)
    assert seen_by_students(website) == {"2026-27": "1500.00"}
    assert not admin_record(website)["needs_attention"]

    # The old quote is history, so the daily check has nothing left to say about it.
    found = check(root / "research", fetch, lambda seconds: None, frozenset({PAGE}))
    assert not any("2026-27.yaml" in place for place in found.quotes_gone.get(PAGE, []))

    # A new year is a file of its own, and last year's stays until it's archived.
    shutil.copy(second, folder / "2027-28.yaml")
    edit(
        folder / "2027-28.yaml",
        ("change_summary: DCU raised the discount.\n", ""),
        ("academic_year: 2026-27", "academic_year: 2027-28"),
        ("amount: 1500", "amount: 1600"),
    )
    release(root, database)
    assert seen_by_students(website) == {"2027-28": "1600.00", "2026-27": "1500.00"}
    edit(second, ("publication_status: published", "publication_status: archived"))
    release(root, database)
    assert seen_by_students(website) == {"2027-28": "1600.00"}
