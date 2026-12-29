"""Refuse a change to a published version file (ADR 0002).

A published year is history: students saw it, and it says why they got the results they did. A
correction is a new version file. The only edit allowed is `publication_status: archived`.

Usage (from the repository root):  python backend/scripts/check_published.py <base>
<base> is the commit to compare with, such as origin/main. CI uses HEAD^1, the commit the change
builds on. Exit code 0 means nothing published was changed; 1 means it was, or can't be checked.
"""

import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
STATUS_LINE = re.compile(r"^publication_status:.*$", re.MULTILINE)


def git(*arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, check=True)
    return done.stdout.decode("utf-8")


def is_unpublished(text: str) -> bool:
    """Read as YAML, like the loader does, so `"published"` in quotes counts as published.

    If the status can't be read, the answer is no, so the file is protected.
    """
    try:
        record = yaml.safe_load(text)
    except yaml.YAMLError:
        return False
    return isinstance(record, dict) and record.get("publication_status") == "unpublished"


def problem(before: str, after: str | None) -> str | None:
    """What's wrong with this change to a version file, if anything. None for `after`: it's gone."""
    if is_unpublished(before):
        return None
    if after is None:
        return "was published, so it can't be deleted or renamed"
    # On Windows, Git may write CRLF line endings into the working copy. That isn't an edit.
    before, after = before.replace("\r\n", "\n"), after.replace("\r\n", "\n")
    archived = STATUS_LINE.sub("publication_status: archived", before, count=1)
    if after in (before, archived):
        return None
    return (
        "was published, so it can't be edited, except to change publication_status to archived. "
        "Put a correction in a new version file"
    )


def main(arguments: list[str]) -> int:
    if len(arguments) != 1:
        print("Usage: python backend/scripts/check_published.py <base>")
        return 1
    try:
        listed = git("ls-tree", "-r", "--name-only", arguments[0], "--", "research/schemes/")
        names = [name for name in listed.splitlines() if not name.endswith("/scheme.yaml")]
        before = {name: git("show", f"{arguments[0]}:{name}") for name in names}
    except subprocess.CalledProcessError as exc:
        print(f"Can't compare with {arguments[0]}: {exc.stderr.decode('utf-8').strip()}")
        return 1
    found = 0
    for name, text in before.items():
        path = ROOT / name
        after = path.read_bytes().decode("utf-8") if path.exists() else None
        if message := problem(text, after):
            print(f"  - {name}: {message}")
            found += 1
    if not found:
        print(f"No published version file was changed ({len(before)} files compared)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
