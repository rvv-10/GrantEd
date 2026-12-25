"""Loading research: complete, repeatable, and all or nothing."""

import copy
import shutil
from pathlib import Path

import pytest
from sqlalchemy import Connection, Engine, select, text
from sqlalchemy.exc import IntegrityError

from app.tables import metadata
from scripts import load_research, validate_research
from scripts.load_research import Research, load, read_research

REPO = Path(__file__).resolve().parents[4]


@pytest.fixture(scope="module")
def real() -> Research:
    return read_research(REPO / "research")


@pytest.fixture
def research(real: Research) -> Research:
    """The real research, free to change."""
    return copy.deepcopy(real)


def contents(db: Connection) -> dict[str, list[str]]:
    """Every row of every table, without the ids of child rows, which are new each time."""
    found = {}
    for name, table in metadata.tables.items():
        columns = [c for c in table.c if not (c.name == "id" and name in load_research.CHILDREN)]
        found[name] = sorted(repr(tuple(row)) for row in db.execute(select(*columns)))
    return found


def check_deferred_rules(db: Connection) -> None:
    """What a commit would do."""
    db.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))


def test_every_row_arrives(db: Connection, real: Research) -> None:
    load(db, real)
    check_deferred_rules(db)
    assert {name: len(rows) for name, rows in contents(db).items()} == {
        name: len(rows) for name, rows in real.rows.items()
    }


def test_loading_twice_changes_nothing(db: Connection, real: Research) -> None:
    """Includes the versions' generated ids, so a page being read keeps pointing at real rows."""
    load(db, real)
    first = contents(db)
    load(db, real)
    assert contents(db) == first


def test_a_change_replaces_the_old_value(db: Connection, research: Research) -> None:
    load(db, research)
    research.rows["schemes"][0]["name"] = "New name"
    research.rows["amount_schedule"][0]["amount"] = 1
    load(db, research)
    schemes, amounts = metadata.tables["schemes"], metadata.tables["amount_schedule"]
    assert "New name" in db.scalars(select(schemes.c.name)).all()
    assert 1 in db.scalars(select(amounts.c.amount)).all()
    assert len(contents(db)["schemes"]) == len(research.rows["schemes"])


def test_an_entry_removed_from_the_yaml_disappears(
    db: Connection, real: Research, tmp_path: Path
) -> None:
    load(db, real)
    shutil.copytree(REPO / "research", tmp_path / "research")
    (tmp_path / "research/schemes/sch-roi-rtc/2027.yaml").unlink()
    shutil.rmtree(tmp_path / "research/schemes/sch-roi-ucd-cnf")
    load(db, read_research(tmp_path / "research"))
    versions = metadata.tables["scheme_versions"]
    left = {tuple(row) for row in db.execute(select(versions.c.scheme_id, versions.c.year))}
    assert ("SCH-ROI-RTC", "2026") in left
    assert ("SCH-ROI-RTC", "2027") not in left
    after = contents(db)
    assert len(left) == len(real.rows["scheme_versions"]) - 2
    assert not any("SCH-ROI-UCD-CNF" in row for rows in after.values() for row in rows)


def test_an_entry_can_change_its_id_and_keep_its_url(db: Connection, research: Research) -> None:
    load(db, research)
    old = research.rows["sources"][0]["id"]
    for rows in research.rows.values():
        for row in rows:
            for column in ("id", "source_id"):
                if row.get(column) == old:
                    row[column] = "SRC-RENAMED"
    load(db, research)
    check_deferred_rules(db)
    ids = db.scalars(select(metadata.tables["sources"].c.id)).all()
    assert "SRC-RENAMED" in ids and old not in ids


def test_two_sources_with_one_url_are_still_refused(db: Connection, research: Research) -> None:
    first, second, *_ = research.rows["sources"]
    second["url"] = first["url"]
    load(db, research)
    with pytest.raises(IntegrityError, match="uq_sources_url"):
        check_deferred_rules(db)


def test_links_to_unrecorded_schemes_are_skipped_and_reported(
    db: Connection, tmp_path: Path
) -> None:
    shutil.copytree(REPO / "research", tmp_path / "research")
    shutil.rmtree(tmp_path / "research/schemes/sch-roi-susi-fee")
    research = read_research(tmp_path / "research")
    assert "SCH-NI-SCL -> SCH-ROI-SUSI-FEE: no scheme record yet" in research.skipped
    load(db, research)


# --- The command itself ---------------------------------------------------------------------------


@pytest.fixture
def command(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """`main()` pointed at a private copy of research/, and at a database that isn't there."""
    shutil.copytree(REPO / "research", tmp_path / "research")
    monkeypatch.setattr(validate_research, "ROOT", tmp_path)
    monkeypatch.setattr(validate_research, "RESEARCH", tmp_path / "research")
    monkeypatch.setattr(validate_research, "errors", [])
    (tmp_path / "docs").mkdir()
    shutil.copy(REPO / "docs/fields.md", tmp_path / "docs")
    monkeypatch.setenv("GRANTED_ENVIRONMENT", "test")
    monkeypatch.setenv("GRANTED_DATABASE_URL", "postgresql+psycopg://nobody@127.0.0.1:1/none")
    return tmp_path / "research"


def test_invalid_research_stops_before_the_database(
    command: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(load_research, "make_engine", lambda _: pytest.fail("opened a database"))
    path = command / "schemes/sch-roi-rtc/2026.yaml"
    path.write_text(path.read_text(encoding="utf-8").replace("paid_to:", "paid_too:"), "utf-8")
    assert load_research.main() == 1
    assert "Nothing was loaded" in capsys.readouterr().out


def test_an_unreachable_database_is_explained(
    command: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert load_research.main() == 1
    output = capsys.readouterr().out
    assert "Nothing was loaded" in output and "Is the database running" in output


def test_a_failure_part_way_leaves_the_old_data(migrated: Engine, research: Research) -> None:
    """One transaction: the good rows before the bad one are undone too."""
    with migrated.connect() as connection:
        before = contents(connection)
    research.rows["evidence"][-1]["source_id"] = "SRC-NOPE"
    with pytest.raises(IntegrityError), migrated.begin() as connection:
        load(connection, research)
    with migrated.connect() as connection:
        assert contents(connection) == before
