"""The migration builds the documented tables, matches the models, and can be undone."""

import re
from pathlib import Path

from sqlalchemy import Connection, Engine, text

from app.tables import metadata
from tests.integration.database.conftest import migrate

DESIGN = Path(__file__).resolve().parents[4] / "docs" / "database.md"

COLUMNS = """
    SELECT table_name, column_name, data_type, is_nullable, column_default, is_identity,
           numeric_precision, numeric_scale
    FROM information_schema.columns
    WHERE table_schema = 'public' AND table_name <> 'alembic_version'
"""
CONSTRAINTS = """
    SELECT conrelid::regclass::text, conname, pg_get_constraintdef(oid)
    FROM pg_constraint
    WHERE connamespace = 'public'::regnamespace AND conrelid <> 0
      AND conrelid::regclass::text <> 'alembic_version'
"""
INDEXES = """
    SELECT tablename, indexname, indexdef FROM pg_indexes
    WHERE schemaname = 'public' AND tablename <> 'alembic_version'
"""


def snapshot(connection: Connection) -> dict[str, set[tuple]]:
    """What PostgreSQL itself says it built."""
    queries = {"columns": COLUMNS, "constraints": CONSTRAINTS, "indexes": INDEXES}
    return {
        name: {tuple(row) for row in connection.execute(text(q))} for name, q in queries.items()
    }


def test_the_migration_matches_the_models_and_can_be_undone(empty_database: Engine) -> None:
    """Alembic's own comparison skips CHECK and EXCLUDE constraints, so compare the real thing."""
    with empty_database.connect() as connection:
        migrate(connection, "head")
        migrated = snapshot(connection)
        migrate(connection, "base")
        assert not any(snapshot(connection).values())
        connection.execute(text("CREATE EXTENSION btree_gist"))
        metadata.create_all(connection)
        from_models = snapshot(connection)
        connection.rollback()
    assert len({row[0] for row in migrated["columns"]}) == 12
    for part, rows in from_models.items():
        assert migrated[part] == rows


def test_the_design_document_names_every_table_and_column() -> None:
    section = DESIGN.read_text(encoding="utf-8").split("## Tables", 1)[1].split("## Fixed lists")[0]
    documented = {}
    for line in section.splitlines():
        if match := re.match(r"\| `(\w+)` \|", line):
            documented[match[1]] = set(re.findall(r"`(\w+)`", line))
    assert set(documented) == set(metadata.tables)
    for name, table in metadata.tables.items():
        generated = {"id"} & set(table.columns.keys())
        assert set(table.columns.keys()) - documented[name] - generated == set(), name
