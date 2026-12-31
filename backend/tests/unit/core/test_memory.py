"""What's kept between requests, with a pretend database that counts how often it's asked."""

from types import SimpleNamespace

import pytest

from app.core import memory
from app.core.memory import Memory, recall


class FakeSession:
    def __init__(self, kept: Memory | None, last_load: int = 1) -> None:
        self.info = {"memory": kept} if kept else {}
        self.last_load = last_load
        self.asked = 0

    def scalar(self, _: object) -> int:
        self.asked += 1
        return self.last_load

    def expunge_all(self) -> None:
        pass


@pytest.fixture
def looked_up() -> SimpleNamespace:
    counter = SimpleNamespace(times=0)

    def find() -> int:
        counter.times += 1
        return counter.times

    counter.find = find
    return counter


def test_it_looks_things_up_once_until_the_next_load(looked_up: SimpleNamespace) -> None:
    kept = Memory()
    for _ in range(3):
        assert recall(FakeSession(kept), "rules", looked_up.find) == 1
    assert recall(FakeSession(kept, last_load=2), "rules", looked_up.find) == 2
    assert recall(FakeSession(kept, last_load=2), "rules", looked_up.find) == 2


def test_a_request_asks_about_the_load_only_once(looked_up: SimpleNamespace) -> None:
    session = FakeSession(Memory())
    recall(session, "rules", looked_up.find)
    recall(session, "sources", looked_up.find)
    assert (session.asked, looked_up.times) == (1, 2)


def test_without_a_memory_it_looks_every_time(looked_up: SimpleNamespace) -> None:
    session = FakeSession(None)
    assert [recall(session, "rules", looked_up.find) for _ in range(2)] == [1, 2]
    assert session.asked == 0


def test_a_failed_lookup_is_not_kept(looked_up: SimpleNamespace) -> None:
    kept = Memory()
    with pytest.raises(ZeroDivisionError):
        recall(FakeSession(kept), "rules", lambda: 1 / 0)
    assert recall(FakeSession(kept), "rules", looked_up.find) == 1


def test_it_never_grows_past_its_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(memory, "MOST_KEPT", 3)
    kept = Memory()
    for day in range(20):
        assert recall(FakeSession(kept), ("list", day), lambda day=day: day) == day
        assert len(kept.found) <= 3
