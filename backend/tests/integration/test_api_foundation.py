"""The app starts, says it's healthy, and keeps answers out of logs and error messages."""

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core.settings import Environment, Settings
from app.main import create_app

DATABASE = "postgresql+psycopg://nobody@127.0.0.1:1/none"  # nothing listens there
SECRET = "987654"  # stands in for a student's answer


class Answers(BaseModel):
    income: int


@pytest.fixture
def app() -> FastAPI:
    app = create_app(Settings(environment=Environment.TEST, database_url=DATABASE))

    @app.post("/echo/{item}")
    def echo(item: str, answers: Answers) -> dict[str, str]:
        return {"item": item}

    @app.post("/crash")
    def crash(answers: Answers) -> None:
        raise ValueError(f"bad income {answers.income}")

    return app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app)


@pytest.fixture
def logs(app: FastAPI, caplog: pytest.LogCaptureFixture) -> pytest.LogCaptureFixture:
    caplog.set_level(logging.DEBUG)
    return caplog


def test_health_is_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_the_log_names_the_function_that_answered(
    client: TestClient, logs: pytest.LogCaptureFixture
) -> None:
    client.get("/api/v1/health")
    assert any(r.getMessage().startswith("GET health.read_health 200 ") for r in logs.records)


def test_a_request_is_logged_without_its_contents(
    client: TestClient, logs: pytest.LogCaptureFixture
) -> None:
    url = f"/echo/{SECRET}?income={SECRET}"
    response = client.post(url, json={"income": int(SECRET)}, headers={"X-Note": SECRET})
    assert response.status_code == 200
    lines = [r.getMessage() for r in logs.records if r.name == "granted.requests"]
    assert len(lines) == 1
    assert lines[0].startswith("POST test_api_foundation.echo 200 ")
    assert SECRET not in "".join(lines)


def test_an_unknown_path_is_not_logged(client: TestClient, logs: pytest.LogCaptureFixture) -> None:
    assert client.get(f"/{SECRET}").status_code == 404
    lines = [r.getMessage() for r in logs.records if r.name == "granted.requests"]
    assert lines[0].startswith("GET (no route) 404 ")


def test_an_invalid_answer_is_not_sent_back(client: TestClient) -> None:
    response = client.post("/echo/a", json={"income": f"about {SECRET}"})
    assert response.status_code == 422
    (problem,) = response.json()["detail"]
    assert (problem["field"], problem["problem"]) == (["body", "income"], "int_parsing")
    assert "valid integer" in problem["message"]
    assert SECRET not in response.text


def test_a_bad_request_gets_a_short_reply(client: TestClient) -> None:
    wrong = {f"question_{number}": 1 for number in range(2_000)}
    response = client.post("/api/v1/eligibility/evaluate", json=wrong)
    assert response.status_code == 422
    assert len(response.json()["detail"]) == 20
    assert len(response.content) < 5_000


def test_an_unreachable_database_gives_a_clear_503(client: TestClient) -> None:
    response = client.post("/api/v1/eligibility/evaluate", json={})
    assert response.status_code == 503
    assert "try again soon" in response.json()["detail"]


def test_a_crash_gives_a_clean_500_and_a_safe_log(
    client: TestClient, logs: pytest.LogCaptureFixture
) -> None:
    response = client.post("/crash", json={"income": int(SECRET)})
    assert response.status_code == 500
    assert response.json() == {"detail": "Something went wrong."}
    server_logs = [r for r in logs.records if not r.name.startswith("httpx")]
    text = "".join(r.getMessage() + str(r.exc_text or "") for r in server_logs)
    assert "unexpected ValueError at " in text
    assert "crash" in text
    assert SECRET not in text
