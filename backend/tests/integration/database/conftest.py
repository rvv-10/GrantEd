"""A real PostgreSQL database for each test run, created empty and dropped at the end.

Set GRANTED_TEST_DATABASE_URL to a server where the user may create databases. The tests never
touch the database named in the URL: they make their own beside it.
"""

import os
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, Engine, create_engine, make_url, text

BACKEND = Path(__file__).resolve().parents[3]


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
