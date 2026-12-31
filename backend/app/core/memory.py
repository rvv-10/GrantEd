"""Keeps the research in memory between requests, because it changes only when it's loaded again.

Reading and checking every rule for each request took most of its time, so one visitor could keep
the server too busy for anyone else.

It must never hold an answer (ADR 0001). Whatever is kept has to be the same for every student, and
`find` isn't given the answers.
"""

from collections.abc import Callable, Hashable
from threading import RLock
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

# Every load deletes the evidence and adds it again under new numbers, so this changes each time.
LAST_LOAD = text("SELECT max(id) FROM evidence")
MOST_KEPT = 300  # each scheme is kept for one day, so yesterday's have to go at some point


class Memory:
    """One for each app. A session that belongs to a request carries it in `session.info`."""

    def __init__(self) -> None:
        self.found: dict[Hashable, Any] = {}
        self.last_load: int | None = None
        self.lock = RLock()  # one thread looks things up, and the others wait for what it finds

    def recall[T](self, last_load: int | None, key: Hashable, find: Callable[[], T]) -> T:
        with self.lock:
            if last_load != self.last_load:
                self.found.clear()
                self.last_load = last_load
            if key not in self.found:
                found = find()
                if len(self.found) >= MOST_KEPT:
                    self.found.clear()
                self.found[key] = found
            return self.found[key]


def recall[T](session: Session, key: Hashable, find: Callable[[], T]) -> T:
    """What `find` gave last time, unless the research was loaded again since.

    What comes back is shared, so nobody may change it. A session without a memory, as in a script,
    looks it up each time.
    """
    memory: Memory | None = session.info.get("memory")
    if memory is None:
        return find()
    if "last_load" not in session.info:  # once for each request, which sees one moment in time
        session.info["last_load"] = session.scalar(LAST_LOAD)

    def find_and_let_go() -> T:
        found = find()
        session.expunge_all()  # rows outlive this session, so they mustn't belong to it
        return found

    return memory.recall(session.info["last_load"], key, find_and_let_go)
