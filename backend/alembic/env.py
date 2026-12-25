"""Alembic's entry point: connect, then run the migrations in one transaction."""

from alembic import context
from sqlalchemy import Connection

from app.core.database import make_engine
from app.core.settings import load_settings
from app.tables import metadata


def run(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    raise SystemExit("Offline mode isn't set up: these migrations always run on a real database.")

given: Connection | None = context.config.attributes.get("connection")  # tests pass their own
if given is not None:
    run(given)
else:
    with make_engine(load_settings()).connect() as connection:
        run(connection)
