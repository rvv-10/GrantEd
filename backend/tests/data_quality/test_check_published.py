"""A published version file can't be changed, except to archive it."""

import subprocess
from pathlib import Path

import pytest

from scripts import check_published

NAME = "research/schemes/sch-roi-a/2026.yaml"
PUBLISHED = "scheme: SCH-ROI-A\npublication_status: published\namounts: 1000\n"


def git(folder: Path, *arguments: str) -> None:
    who = ("-c", "user.name=Test", "-c", "user.email=test@example.test")
    subprocess.run(["git", *who, *arguments], cwd=folder, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A small Git repository with one published version."""
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "config", "core.autocrlf", "false")
    git(tmp_path, "config", "commit.gpgsign", "false")
    write(tmp_path, PUBLISHED)
    write(tmp_path, "id: SCH-ROI-A\n", "research/schemes/sch-roi-a/scheme.yaml")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "--quiet", "-m", "Publish")
    monkeypatch.setattr(check_published, "ROOT", tmp_path)
    return tmp_path


def write(repo: Path, text: str, name: str = NAME) -> None:
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_bytes(text.encode("utf-8"))


ARCHIVED = PUBLISHED.replace(": published", ": archived")


@pytest.mark.parametrize(
    "text",
    [PUBLISHED, ARCHIVED, PUBLISHED.replace("\n", "\r\n")],
    ids=["same", "archived", "Windows"],
)
def test_an_allowed_change_passes(repo: Path, text: str) -> None:
    write(repo, text)
    write(repo, "id: SCH-ROI-A\nname: A better name\n", "research/schemes/sch-roi-a/scheme.yaml")
    write(repo, PUBLISHED, "research/schemes/sch-roi-a/2027.yaml")
    assert check_published.main(["HEAD"]) == 0


@pytest.mark.parametrize(
    "text",
    [
        PUBLISHED.replace("1000", "1150"),
        ARCHIVED.replace("1000", "1150"),  # archiving can't hide another edit
        PUBLISHED.replace(": published", ": unpublished"),  # or it could be edited next time
        PUBLISHED + "# a comment\n",
        "",
    ],
    ids=["amount", "archived and edited", "unpublished", "comment", "emptied"],
)
def test_any_other_change_is_refused(
    repo: Path, text: str, capsys: pytest.CaptureFixture[str]
) -> None:
    write(repo, text)
    assert check_published.main(["HEAD"]) == 1
    assert f"{NAME}: was published" in capsys.readouterr().out


@pytest.mark.parametrize(
    "status",
    ['publication_status: "published"', '"publication_status": published', "publication_status:"],
    ids=["value in quotes", "key in quotes", "empty"],
)
def test_the_way_the_status_is_written_does_not_matter(repo: Path, status: str) -> None:
    written = PUBLISHED.replace("publication_status: published", status)
    write(repo, written)
    git(repo, "commit", "--quiet", "-am", "Written another way")
    assert check_published.main(["HEAD"]) == 0
    write(repo, written.replace("1000", "1150"))
    assert check_published.main(["HEAD"]) == 1


def test_a_file_that_is_not_yaml_is_protected(repo: Path) -> None:
    write(repo, "publication_status: unpublished\namounts: [\n")
    git(repo, "commit", "--quiet", "-am", "Broken")
    write(repo, "publication_status: unpublished\namounts: []\n")
    assert check_published.main(["HEAD"]) == 1


def test_an_archived_version_stays_archived(repo: Path) -> None:
    write(repo, ARCHIVED)
    git(repo, "commit", "--quiet", "-am", "Archive")
    assert check_published.main(["HEAD"]) == 0
    write(repo, PUBLISHED)
    assert check_published.main(["HEAD"]) == 1


def test_a_published_version_cannot_be_deleted(repo: Path) -> None:
    (repo / NAME).unlink()
    assert check_published.main(["HEAD"]) == 1


def test_an_unpublished_version_can_be_edited_and_published(repo: Path) -> None:
    write(repo, PUBLISHED.replace(": published", ": unpublished"), NAME.replace("2026", "2025"))
    git(repo, "add", ".")
    git(repo, "commit", "--quiet", "-m", "Draft")
    write(repo, PUBLISHED.replace("1000", "900"), NAME.replace("2026", "2025"))
    assert check_published.main(["HEAD"]) == 0


def test_it_fails_when_it_cannot_compare(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert check_published.main(["no-such-commit"]) == 1
    assert check_published.main([]) == 1
    assert "Can't compare" in capsys.readouterr().out
