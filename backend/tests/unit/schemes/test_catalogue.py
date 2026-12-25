"""Whether a window is open, and how a rule is described."""

from datetime import date

import pytest

from app.eligibility.rules import parse_rule
from app.schemes.schemas import WindowStatus
from app.schemes.service import describe_rule, window_status
from app.sources.models import Source

OPENS, CLOSES = date(2026, 4, 1), date(2026, 11, 5)


@pytest.mark.parametrize(
    ("today", "status"),
    [
        (date(2026, 3, 31), WindowStatus.NOT_OPEN_YET),
        (date(2026, 4, 1), WindowStatus.OPEN),
        (date(2026, 11, 5), WindowStatus.OPEN),
        (date(2026, 11, 6), WindowStatus.CLOSED),
    ],
)
def test_the_first_and_last_days_count_as_open(today: date, status: WindowStatus) -> None:
    assert window_status(OPENS, CLOSES, {}, today) is status


@pytest.mark.parametrize(
    ("opens_on", "closes_on", "missing", "status"),
    [
        (None, CLOSES, {"opens_on": "not_stated"}, WindowStatus.CHECK),
        (OPENS, None, {"closes_on": "not_stated"}, WindowStatus.CHECK),
        (None, None, {"opens_on": "not_stated", "closes_on": "not_stated"}, WindowStatus.CHECK),
        (
            None,
            None,
            {"opens_on": "not_stated", "closes_on": "not_applicable"},
            WindowStatus.CHECK,
        ),
        (OPENS, None, {"closes_on": "not_applicable"}, WindowStatus.OPEN),
        (None, CLOSES, {"opens_on": "not_applicable"}, WindowStatus.OPEN),
        (
            None,
            None,
            {"opens_on": "not_applicable", "closes_on": "not_applicable"},
            WindowStatus.NO_DATES,
        ),
    ],
)
def test_it_never_says_open_without_dates_that_show_it(
    opens_on: date | None, closes_on: date | None, missing: dict, status: WindowStatus
) -> None:
    assert window_status(opens_on, closes_on, missing, date(2026, 6, 1)) is status


def test_a_passed_deadline_is_closed_even_if_the_opening_date_is_missing() -> None:
    missing = {"opens_on": "not_stated"}
    assert window_status(None, CLOSES, missing, date(2026, 12, 25)) is WindowStatus.CLOSED


def test_a_rule_keeps_its_shape_and_drops_the_machinery() -> None:
    about = {"basis": "official", "source": "SRC-A", "locator": "Top", "quote": "Exactly this."}
    condition = {"id": "a", "plain_english": "You study.", "field": "x", "operator": "equals"}
    rule = parse_rule(
        {
            "any": [
                {"not": {"condition": {**condition, "value": True, **about}}},
                {"manual": {"id": "m", "plain_english": "Ask.", "kind": "exception", **about}},
            ]
        }
    )
    links = {"SRC-A": Source(id="SRC-A", title="A page", url="https://example.test/")}
    described = describe_rule(rule, links).model_dump()
    assert described["kind"] == "any"
    first, second = described["items"]
    assert first["kind"] == "not"
    assert first["items"][0]["plain_english"] == "You study."
    assert (second["kind"], second["source"]["title"]) == ("exception", "A page")
    assert "operator" not in str(described)
