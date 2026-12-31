"""The API keeps the research in memory, never an answer, and notices when it's loaded again."""

import random
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from sqlalchemy import Engine, event

from scripts.load_research import load, read_research
from tests.integration.database.conftest import BACKEND, client_for, migrate, new_database
from tests.integration.database.test_evaluate_endpoint import FIRST_YEAR, STUDENT

EVALUATE = "/api/v1/eligibility/evaluate"
QUESTIONS = "/api/v1/eligibility/questions"


def queries(engine: Engine, work: object) -> list[str]:
    sent: list[str] = []

    def note(_c: object, _k: object, statement: str, *_: object) -> None:
        sent.append(statement)

    event.listen(engine, "before_cursor_execute", note)
    try:
        work()
    finally:
        event.remove(engine, "before_cursor_execute", note)
    return sent


def test_only_the_first_request_reads_the_research(preview: TestClient) -> None:
    """It counts the queries, because a time limit would fail on a busy computer."""
    asks = (
        lambda: preview.post(EVALUATE, json=STUDENT),
        lambda: preview.post(QUESTIONS, json=STUDENT),
        lambda: preview.get("/api/v1/schemes"),
        lambda: preview.get("/api/v1/schemes/SCH-ROI-SAF"),
    )
    for ask in asks:
        assert ask().status_code == 200
        assert queries(preview.app.state.engine, ask) == ["SELECT max(id) FROM evidence"]


def test_no_answer_is_kept(preview: TestClient) -> None:
    """What's in memory is the same whoever asked, and in whatever order."""
    kept = preview.app.state.memory.found
    preview.post(EVALUATE, json={})
    preview.post(QUESTIONS, json={})
    before = {key: repr(value) for key, value in kept.items()}
    marked = {"household_income_eur": {"low": 7654321, "high": 7654322}}
    for answers in (STUDENT, FIRST_YEAR | marked, {"college": "qub"}):
        preview.post(EVALUATE, json=answers)
        preview.post(QUESTIONS, json=answers)
    assert {key: repr(value) for key, value in kept.items()} == before
    assert "7654321" not in str(before)


def test_one_students_results_never_change_anothers(preview: TestClient) -> None:
    students = [{}, STUDENT, FIRST_YEAR, {"college": "qub"}, {"study_mode": "part_time"}] * 2
    first = [preview.post(EVALUATE, json=answers).json() for answers in students[:5]]
    random.Random(1).shuffle(students)
    for answers in students:
        same = [{}, STUDENT, FIRST_YEAR, {"college": "qub"}, {"study_mode": "part_time"}]
        assert preview.post(EVALUATE, json=answers).json() == first[same.index(answers)]


def test_a_made_up_id_takes_no_room(preview: TestClient) -> None:
    preview.get("/api/v1/schemes")
    before = set(preview.app.state.memory.found)
    for made_up in ("SCH-ROI-NOPE", "SCH-NI-SCL", "%00", "x" * 2000):
        assert preview.get(f"/api/v1/schemes/{made_up}").status_code == 404
    assert set(preview.app.state.memory.found) == before


def test_a_new_load_is_seen_at_once() -> None:
    """Also when a scheme is taken down, which can't wait for a restart."""
    research = read_research(BACKEND.parent / "research")
    with new_database() as engine:
        with engine.begin() as connection:
            migrate(connection, "head")
            load(connection, research)
        for client in client_for(engine, preview=True):
            listed = {scheme["id"] for scheme in client.get("/api/v1/schemes").json()}
            assert "SCH-ROI-SAF" in listed
            for version in research.rows["scheme_versions"]:
                if version["scheme_id"] == "SCH-ROI-SAF":
                    version["publication_status"] = "archived"
                    version["published_on"] = "2026-12-01"
            with engine.begin() as connection:
                load(connection, research)
            now = {scheme["id"] for scheme in client.get("/api/v1/schemes").json()}
            assert listed - now == {"SCH-ROI-SAF"}
            assert client.get("/api/v1/schemes/SCH-ROI-SAF").status_code == 404
            results = client.post(EVALUATE, json={}).json()["results"]
            assert "SCH-ROI-SAF" not in {result["scheme_id"] for result in results}


def test_a_crowd_does_not_lock_it_up(published_database: Engine) -> None:
    """More requests at once than there are threads (40) and connections (15).

    Each used to wait for something another one had, until they all gave up after 30 seconds.
    """
    for client in client_for(published_database, preview=True):
        client.get("/api/v1/schemes")
        with ThreadPoolExecutor(120) as crowd:
            asked = [crowd.submit(client.post, QUESTIONS, json=STUDENT) for _ in range(240)]
            codes = {reply.result().status_code for reply in asked}
        assert codes == {200}
