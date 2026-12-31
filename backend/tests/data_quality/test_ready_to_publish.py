"""Nothing may reach students while the privacy notice still has gaps."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


def test_nothing_is_published_while_the_privacy_notice_has_gaps() -> None:
    """For one, students must be told who's responsible (GDPR Article 13(1)(a))."""
    versions = [
        yaml.safe_load(path.read_text(encoding="utf-8"))
        for path in (ROOT / "research" / "schemes").glob("*/2*.yaml")
    ]
    assert versions
    if any(version["publication_status"] == "published" for version in versions):
        page = (ROOT / "frontend/src/pages/PrivacyPage.tsx").read_text(encoding="utf-8")
        assert page.count("<Missing>") == 0
