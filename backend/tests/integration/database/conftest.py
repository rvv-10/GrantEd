"""A real PostgreSQL database for each test run, created empty and dropped at the end.

Set GRANTED_TEST_DATABASE_URL to a server where the user may create databases. The tests never
touch the database named in the URL: they make their own beside it.
"""

import os
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Connection, Engine, create_engine, make_url, text

from app.api.dependencies import today
from app.core.settings import Environment, Settings
from app.main import create_app
from scripts.load_research import load, read_research

BACKEND = Path(__file__).resolve().parents[3]
# The real records aren't published. The API tests publish three, and archive one, in a database
# of their own.
PUBLISHED = {"SCH-ROI-SAF", "SCH-ROI-SUSI-FEE", "SCH-ROI-UCD-CNF"}
ARCHIVED = "SCH-NI-SCL"


def migrate(connection: Connection, target: str) -> None:
    """Move to a revision. "base" undoes everything."""
    config = Config(BACKEND / "alembic.ini")
    config.attributes["connection"] = connection
    move = command.downgrade if target == "base" else command.upgrade
    move(config, target)


@contextmanager
def new_database() -> Iterator[Engine]:
    url = os.environ.get("GRANTED_TEST_DATABASE_URL")
    if not url:
        if os.environ.get("CI"):
            pytest.fail("CI must run the database tests: GRANTED_TEST_DATABASE_URL isn't set")
        pytest.skip("GRANTED_TEST_DATABASE_URL isn't set")
    name = f"granted_test_{uuid.uuid4().hex}"
    server = create_engine(url, isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text(f"CREATE DATABASE {name}"))
    engine = create_engine(make_url(url).set(database=name))
    try:
        yield engine
    finally:
        engine.dispose()
        with server.connect() as connection:
            connection.execute(text(f"DROP DATABASE {name}"))
        server.dispose()


@pytest.fixture(scope="session")
def empty_database() -> Iterator[Engine]:
    with new_database() as engine:
        yield engine


@pytest.fixture(scope="session")
def migrated(empty_database: Engine) -> Engine:
    with empty_database.begin() as connection:
        migrate(connection, "head")
    return empty_database


@pytest.fixture
def db(migrated: Engine) -> Iterator[Connection]:
    """A connection whose changes are thrown away, so tests can't affect each other."""
    with migrated.connect() as connection:
        yield connection
        connection.rollback()


# --- The API on a database with a few published schemes -------------------------------------------


@pytest.fixture(scope="session")
def published_database() -> Iterator[Engine]:
    research = read_research(BACKEND.parent / "research")
    for version in research.rows["scheme_versions"]:
        chosen = version["scheme_id"] in {*PUBLISHED, ARCHIVED}
        version["publication_status"] = "published" if chosen else "unpublished"
        version["published_on"] = date(2027, 1, 20) if chosen else None
        if version["scheme_id"] == ARCHIVED:
            version["publication_status"] = "archived"
    with new_database() as engine:
        with engine.begin() as connection:
            migrate(connection, "head")
        with engine.begin() as connection:
            load(connection, research)
        yield engine


def client_for(database: Engine, *, preview: bool) -> Iterator[TestClient]:
    url = database.url.render_as_string(hide_password=False)
    settings = Settings(environment=Environment.TEST, database_url=url, preview_verified=preview)
    app = create_app(settings)
    app.dependency_overrides[today] = lambda: date(2026, 12, 25)
    with TestClient(app) as client:  # `with` closes the connections at the end
        yield client


@pytest.fixture(scope="session")
def client(published_database: Engine) -> Iterator[TestClient]:
    yield from client_for(published_database, preview=False)


@pytest.fixture(scope="session")
def preview(published_database: Engine) -> Iterator[TestClient]:
    yield from client_for(published_database, preview=True)
