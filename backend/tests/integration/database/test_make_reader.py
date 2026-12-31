"""The API's own database user can read, and can't do anything else, whatever the API asks for."""

import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import ProgrammingError

from scripts.make_reader import make_reader
from tests.integration.database.conftest import client_for


@pytest.fixture(scope="module")
def reader(published_database: Engine) -> Iterator[Engine]:
    """A user with a name of its own, because users belong to the server and not to a database."""
    name = f"reader_{uuid.uuid4().hex}"
    with published_database.begin() as connection:
        make_reader(connection, name, "first")
    with published_database.begin() as connection:
        make_reader(connection, name, "it's 100% new")  # the second run changes the password
    url = published_database.url.set(username=name, password="it's 100% new")
    engine = create_engine(url)
    yield engine
    engine.dispose()
    with published_database.begin() as connection:
        connection.execute(text(f"DROP OWNED BY {name}"))
        connection.execute(text(f"DROP ROLE {name}"))


@pytest.mark.parametrize(
    "statement",
    [
        "INSERT INTO organisations SELECT * FROM organisations",
        "UPDATE schemes SET name = 'x'",
        "DELETE FROM schemes",
        "TRUNCATE evidence",
        "DROP TABLE evidence",
        "CREATE TABLE answers (answer text)",
        "CREATE TEMPORARY TABLE answers (answer text)",
        "COPY schemes TO PROGRAM 'cat'",
        "CREATE ROLE another",
    ],
)
def test_the_reader_can_change_nothing(reader: Engine, statement: str) -> None:
    """In a transaction that may write, so only the user's own rights can stop it."""
    with (
        reader.connect() as connection,
        pytest.raises(ProgrammingError, match="permission denied|must be owner"),
    ):
        connection.execute(text(statement))


def test_every_request_works_as_the_reader(reader: Engine) -> None:
    for client in client_for(reader, preview=True):
        assert_all_work(client)


def assert_all_work(client: TestClient) -> None:
    schemes = client.get("/api/v1/schemes").json()
    assert schemes
    assert client.get(f"/api/v1/schemes/{schemes[0]['id']}").status_code == 200
    assert client.get("/api/v1/admin/review").status_code == 200
    for request in ("evaluate", "questions"):
        assert client.post(f"/api/v1/eligibility/{request}", json={}).status_code == 200


def test_the_password_never_reaches_postgresql_as_it_is(published_database: Engine) -> None:
    name = f"reader_{uuid.uuid4().hex}"
    with published_database.connect() as connection:  # thrown away at the end
        make_reader(connection, name, "made-up-secret")
        kept = connection.execute(
            text("SELECT rolpassword FROM pg_authid WHERE rolname = :name"), {"name": name}
        ).scalar_one()
    assert kept.startswith("SCRAM-SHA-256$")
