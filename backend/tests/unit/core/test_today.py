"""Deadlines are judged by the date in Ireland, not by UTC."""

from datetime import UTC, date, datetime, tzinfo

import pytest

from app.api import dependencies


@pytest.mark.parametrize(
    ("utc", "expected"),
    [
        (datetime(2026, 6, 30, 22, 59, tzinfo=UTC), date(2026, 6, 30)),
        (datetime(2026, 6, 30, 23, 0, tzinfo=UTC), date(2026, 7, 1)),  # summer time: UTC+1
        (datetime(2026, 12, 31, 23, 59, tzinfo=UTC), date(2026, 12, 31)),
    ],
)
def test_the_day_changes_at_midnight_in_ireland(
    monkeypatch: pytest.MonkeyPatch, utc: datetime, expected: date
) -> None:
    class Clock(datetime):
        @classmethod
        def now(cls, tz: tzinfo | None = None) -> datetime:
            return utc.astimezone(tz)

    monkeypatch.setattr(dependencies, "datetime", Clock)
    assert dependencies.today() == expected
