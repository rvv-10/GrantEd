"""The lock files hold every package GrantEd installs, and agree with pyproject.toml."""

import re
import tomllib
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[2]
PROJECT = tomllib.loads((BACKEND / "pyproject.toml").read_text(encoding="utf-8"))["project"]
PINNED = re.compile(r"^([a-z0-9][a-z0-9._-]*)==([^\s;]+)", re.MULTILINE)


def locked(name: str) -> dict[str, str]:
    return dict(PINNED.findall((BACKEND / name).read_text(encoding="utf-8")))


def named(requirements: list[str]) -> dict[str, str]:
    """`psycopg[binary]==3.3.11` as {"psycopg": "3.3.11"}. Every one names an exact version."""
    return dict(re.sub(r"\[.*\]", "", requirement).split("==") for requirement in requirements)


@pytest.mark.parametrize(
    ("lock", "requirements"),
    [
        ("requirements.lock", PROJECT["dependencies"]),
        (
            "requirements-dev.lock",
            PROJECT["dependencies"] + PROJECT["optional-dependencies"]["dev"],
        ),
    ],
)
def test_the_lock_is_up_to_date(lock: str, requirements: list[str]) -> None:
    """If this fails, make the lock files again. The command is in CLAUDE.md."""
    assert named(requirements).items() <= locked(lock).items()


def test_the_tests_run_with_the_versions_that_are_deployed() -> None:
    assert locked("requirements.lock").items() <= locked("requirements-dev.lock").items()
