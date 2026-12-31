"""Nothing may reach students while the privacy notice doesn't say who is responsible for GrantEd."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]


def test_nothing_is_published_while_the_privacy_notice_has_gaps() -> None:
    """GDPR Article 13(1)(a): students must be told who the controller is, and how to reach them."""
    versions = [
        yaml.safe_load(path.read_text(encoding="utf-8"))
        for path in (ROOT / "research" / "schemes").glob("*/2*.yaml")
    ]
    assert versions
    if any(version["publication_status"] == "published" for version in versions):
        notice = (ROOT / "frontend/src/notice.ts").read_text(encoding="utf-8")
        page = (ROOT / "frontend/src/pages/PrivacyPage.tsx").read_text(encoding="utf-8")
        assert "name: null" not in notice and "email: null" not in notice
        assert page.count("<Missing>") == 0
