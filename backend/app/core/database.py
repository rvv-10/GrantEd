"""The database engine, and what every table shares. The tables live in their own modules."""

from enum import StrEnum
from typing import Any

from sqlalchemy import CheckConstraint, Engine, MetaData, Text, create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.settings import Settings
from app.core.vocabulary import MissingReason


class Base(DeclarativeBase):
    """Constraints get predictable names, so a migration can find them and an error is readable."""

    metadata = MetaData(
        naming_convention={
            "pk": "pk_%(table_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
        }
    )
    type_annotation_map = {str: Text}


class MissingValues:
    """Adds `missing_values`: for each NULL that needs one, the reason it's missing (ADR 0004)."""

    missing_values: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default="{}")


def make_engine(settings: Settings) -> Engine:
    """Opens no connection until one is used. SQL parameters are kept out of error messages."""
    return create_engine(
        settings.database_url.get_secret_value(),
        hide_parameters=True,
        pool_pre_ping=True,  # replaces a connection the server has closed
        connect_args={"connect_timeout": 5},
    )


def make_read_only(engine: Engine) -> Engine:
    """The same connections, but each transaction can only read, and sees one moment in time.

    PostgreSQL itself refuses a write, so no route can store an answer by mistake (ADR 0001). One
    moment in time means a load can't change the data half way through a request.
    """
    return engine.execution_options(isolation_level="REPEATABLE READ", postgresql_readonly=True)


def one_of(column: str, allowed: type[StrEnum]) -> CheckConstraint:
    """CHECK that a column holds a value from a fixed list."""
    values = ", ".join(f"'{value}'" for value in allowed)
    return CheckConstraint(f"{column} IN ({values})", name=f"{column}_allowed")


def reason_when_missing(*columns: str, also: tuple[str, ...] = ()) -> list[CheckConstraint]:
    """CHECKs that each column is NULL exactly when `missing_values` gives a known reason.

    `also` names other keys that may have a reason, for a value that isn't a column.
    """
    names = ", ".join(f"'{name}'" for name in (*columns, *also))
    reasons = " && ".join(f'@ != "{reason}"' for reason in MissingReason)
    return [
        *(
            CheckConstraint(
                f"({column} IS NULL) = (missing_values ? '{column}')", name=f"{column}_reason"
            )
            for column in columns
        ),
        CheckConstraint(
            f"missing_values - ARRAY[{names}] = '{{}}'::jsonb", name="missing_values_columns"
        ),
        CheckConstraint(
            f"NOT jsonb_path_exists(missing_values, '$.* ? ({reasons})')",
            name="missing_values_reasons",
        ),
    ]
