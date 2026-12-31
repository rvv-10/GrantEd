"""Give the API a PostgreSQL user of its own, which can read the tables and do nothing else.

The containers run this after every load, as the owner of the tables. Someone who broke into the
API would then hold a password that can't change or delete anything, even without the read-only
transactions in app/core/database.py.

From backend/, with GRANTED_READER_PASSWORD set:  python -m scripts.make_reader
"""

import os
import sys

from psycopg.sql import SQL, Identifier, Literal
from sqlalchemy import Connection, text
from sqlalchemy.exc import DBAPIError

from app.core.database import make_engine
from app.core.settings import ConfigurationError, load_settings

READER = "granted_reader"


def make_reader(connection: Connection, name: str, password: str) -> None:
    """Running it again changes nothing, except the password if there's a new one."""
    found = connection.execute(text("SELECT 1 FROM pg_roles WHERE rolname = :name"), {"name": name})
    database = connection.execute(text("SELECT current_database()")).scalar_one()
    driver = connection.connection.driver_connection
    assert driver is not None
    # PostgreSQL gets a scrambled password, so the real one can't end up in its log.
    scrambled = driver.pgconn.encrypt_password(password.encode(), name.encode(), b"scram-sha-256")
    who = Identifier(name)
    statements = [
        SQL("{} ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD {}").format(
            SQL("ALTER" if found.first() else "CREATE"), who, Literal(scrambled.decode())
        ),
        # Everyone may make temporary tables unless told otherwise.
        SQL("REVOKE TEMPORARY ON DATABASE {} FROM PUBLIC").format(Identifier(database)),
        SQL("GRANT USAGE ON SCHEMA public TO {}").format(who),
        # Every time, because a migration may have added a table.
        SQL("GRANT SELECT ON ALL TABLES IN SCHEMA public TO {}").format(who),
    ]
    with driver.cursor() as cursor:
        for statement in statements:
            cursor.execute(statement)


def main() -> int:
    password = os.environ.get("GRANTED_READER_PASSWORD")
    if not password:
        print("Set GRANTED_READER_PASSWORD first. Nothing was changed.")
        return 1
    try:
        with make_engine(load_settings()).begin() as connection:
            make_reader(connection, READER, password)
    except ConfigurationError as error:
        print(f"{error}. Nothing was changed.")
        return 1
    except DBAPIError as error:
        print(f"PostgreSQL said: {str(error.orig).strip()}\nNothing was changed.")
        return 1
    print(f"{READER} can read every table, and nothing else.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
