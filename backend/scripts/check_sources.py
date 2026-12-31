"""Read every official page again, and report the ones that no longer match the research (ADR 0003).

It never changes a record. It writes a report, and .github/workflows/source-check.yml turns that
into a GitHub issue. Claude then reads the page, corrects the record if a fact changed, and adds
the new check to research/sources.yaml. After that, the page is off the list.

What gets reported:
- a quote that's gone from its page. This matters most, because a rule or an amount rests on it
- a page that's gone, or that refuses us
- a page with new words, though every quote is still there. Only if we quote it: news on a home page
  would come up every week

A page that doesn't answer today is only in the log. Pages the owner reads for us, because their
sites refuse automatic visits, can't be checked at all.

The pages are untrusted, so the report never repeats their text: only our own ids and addresses.

Usage, from backend/:  python -m scripts.check_sources <report.md> [SRC-ID ...]
It needs pdftotext (the poppler-utils package) for PDFs. Exit code 1 means no page came back as we
know it, so the check itself is broken, and its report mustn't be used.
"""

import hashlib
import html
import re
import subprocess
import sys
import time
from collections import defaultdict
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

import yaml

RESEARCH = Path(__file__).resolve().parents[2] / "research"
USER_AGENT = "student-support-source-check/1.0"
SECONDS_BETWEEN_PAGES = 2.0
SECONDS_BEFORE_RETRY = 30.0
LONGEST_VISIT = 15 * 60  # seconds of waiting for one site. The whole job gets 30 minutes
LARGEST_PAGE = 20_000_000  # bytes
GONE = {404, 410}
BUSY = {408, 429}  # try again tomorrow


@dataclass(frozen=True)
class Reply:
    status: int  # 0 if there was no answer
    body: bytes = b""


Fetch = Callable[[str], Reply]


@dataclass
class Findings:
    quotes_gone: dict[str, list[str]] = field(default_factory=dict)  # by source: which facts
    pages_gone: list[str] = field(default_factory=list)
    pages_changed: list[str] = field(default_factory=list)
    refused: list[str] = field(default_factory=list)
    only_in_log: dict[str, str] = field(default_factory=dict)  # by source: why
    unchanged: int = 0

    def to_do(self) -> int:
        lists = (self.quotes_gone, self.pages_gone, self.refused, self.pages_changed)
        return sum(map(len, lists))


# --- Reading a page ------------------------------------------------------------------------------


class VisibleText(HTMLParser):
    SKIP = frozenset({"script", "style", "noscript", "svg", "template"})

    def __init__(self, menus: bool) -> None:
        super().__init__()
        self.skip = self.SKIP if menus else self.SKIP | {"nav"}
        self.parts: list[str] = []
        self.skipping = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.skipping += tag in self.skip

    def handle_endtag(self, tag: str) -> None:
        if tag in self.skip and self.skipping:
            self.skipping -= 1

    def handle_data(self, data: str) -> None:
        if not self.skipping:
            self.parts.append(data)


def read_text(body: bytes, menus: bool = True) -> str:
    """The words on the page, with single spaces. A new layout or script doesn't change them."""
    if body.startswith(b"%PDF"):
        done = subprocess.run(
            ["pdftotext", "-layout", "-", "-"], input=body, capture_output=True, timeout=60
        )
        text = done.stdout.decode("utf-8", "replace")
    else:
        page = VisibleText(menus)
        page.feed(body.decode("utf-8", "replace"))
        if page.skipping and not menus:  # a menu with no end would hide the rest of the page
            return read_text(body)
        text = "".join(page.parts)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


# DCU's pages count up from their last edit, so these words change when nothing else does.
LAST_UPDATED = re.compile(r"(Last updated:) ?\d+ [a-z]+(?: \d+ [a-z]+)? ago")


def fingerprint(text: str) -> str:
    """The `content_hash` recorded in sources.yaml."""
    return "sha256:" + hashlib.sha256(LAST_UPDATED.sub(r"\1", text).encode()).hexdigest()


def fingerprints(body: bytes) -> set[str]:
    """
    Either one means the page is as we know it. The second leaves out the menus, because some of
    Maynooth's come in a different order on another day. Record that one for such a page.
    """
    return {fingerprint(read_text(body)), fingerprint(read_text(body, menus=False))}


def without_spaces(text: str) -> str:
    """For comparing a quote: line breaks and curly quotation marks aren't differences."""
    for curly, plain in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        text = text.replace(curly, plain)
    return re.sub(r"\s", "", text)


def is_quoted(quote: str, text: str) -> bool:
    """An ellipsis in a quote means we left words out, so each part must be there."""
    parts = [part for part in re.split(r"\[?(?:…|\.\.\.)\]?", quote) if part.strip()]
    squeezed = without_spaces(text)
    return all(without_spaces(part) in squeezed for part in parts)


# --- What the research says ----------------------------------------------------------------------


def load(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def last_hash(source: dict) -> str | None:
    """From Claude's latest check of the live page. A copy the owner saved can't be compared."""
    checks = [c for c in source.get("checks") or [] if c["by"] == "claude" and "via" not in c]
    return max(checks, key=lambda check: str(check["date"]))["content_hash"] if checks else None


def list_quotes(research: Path) -> Iterator[tuple[str, str, str]]:
    """Each quote behind something a student can see: its source, where we use it, and the words."""
    for path in [research / "institutions.yaml", *sorted(research.glob("schemes/*/*.yaml"))]:
        record = load(path)
        if record.get("publication_status") == "archived":
            continue  # history. Its page may well have moved on to another year
        name = path.relative_to(research).as_posix().removeprefix("schemes/")
        yield from _quotes_in(record, f"{name}: ")


def _quotes_in(node: Any, where: str) -> Iterator[tuple[str, str, str]]:
    if isinstance(node, list):
        for item in node:
            yield from _quotes_in(item, where)
    elif isinstance(node, dict):
        if isinstance(node.get("quote"), str) and isinstance(node.get("source"), str):
            label = node.get("id") or node.get("component") or node.get("locator") or "a fact"
            yield node["source"], f"{where}{label}", node["quote"]
        for item in node.values():
            yield from _quotes_in(item, where)


# --- Fetching, politely --------------------------------------------------------------------------


def fetch_page(url: str) -> Reply:
    request = Request(url, headers={"User-Agent": USER_AGENT})  # noqa: S310
    try:
        with urlopen(request, timeout=40) as response:
            body = response.read(LARGEST_PAGE + 1)
            return Reply(0) if len(body) > LARGEST_PAGE else Reply(response.status, body)
    except HTTPError as exc:
        return Reply(exc.code)
    except (OSError, ValueError):  # no answer, a broken certificate, or a reply that isn't HTTP
        return Reply(0)


def visit_site(
    sources: list[dict], fetch: Fetch, pause: Callable[[float], None]
) -> Iterator[tuple[dict, Reply | None]]:
    """One page at a time, with a gap between them.

    None means robots.txt asks us not to, or asks for a gap too long to finish in one run.
    """
    parts = urlsplit(sources[0]["url"])
    rules = RobotFileParser()
    robots = fetch(f"{parts.scheme}://{parts.netloc}/robots.txt")
    if robots.status == 200:
        try:
            rules.parse(robots.body.decode("utf-8", "replace").splitlines())
        except ValueError:  # such as a gap with thousands of digits. We can't tell what's allowed
            yield from ((source, Reply(0)) for source in sources)
            return
    elif 400 <= robots.status < 500:
        rules.parse([])  # no such file, so no rules (RFC 9309)
    else:  # we can't tell what's allowed, so leave the site alone today
        yield from ((source, Reply(0)) for source in sources)
        return
    gap = max(SECONDS_BETWEEN_PAGES, rules.crawl_delay(USER_AGENT) or 0)
    if gap * len(sources) > LONGEST_VISIT:  # one site mustn't stop the report on all the others
        yield from ((source, None) for source in sources)
        return
    for source in sources:
        if not rules.can_fetch(USER_AGENT, source["url"]):
            yield source, None
            continue
        pause(gap)
        reply = fetch(source["url"])
        if reply.status == 0 or reply.status >= 500:  # often passes
            pause(SECONDS_BEFORE_RETRY)
            reply = fetch(source["url"])
        yield source, reply


# --- Comparing -----------------------------------------------------------------------------------


def check(
    research: Path,
    fetch: Fetch = fetch_page,
    pause: Callable[[float], None] = time.sleep,
    only: frozenset[str] = frozenset(),
) -> Findings:
    quotes = defaultdict(list)
    for source_id, where, quote in list_quotes(research):
        quotes[source_id].append((where, quote))
    sites = defaultdict(list)
    for source in load(research / "sources.yaml")["sources"]:
        if last_hash(source) and (not only or source["id"] in only):
            sites[urlsplit(source["url"]).netloc].append(source)
    with ThreadPoolExecutor(max_workers=8) as pool:  # sites side by side, pages one by one
        visits = pool.map(lambda site: list(visit_site(site, fetch, pause)), sites.values())
        replies = [visit for site in visits for visit in site]
    found = Findings()
    for source, reply in sorted(replies, key=lambda visit: visit[0]["id"]):
        compare(source, reply, quotes[source["id"]], found)
    return found


def compare(
    source: dict, reply: Reply | None, quotes: list[tuple[str, str]], found: Findings
) -> None:
    name = source["id"]
    if reply is None or (400 <= reply.status < 500 and reply.status not in GONE | BUSY):
        found.refused.append(name)
    elif reply.status in GONE:
        found.pages_gone.append(name)
    elif reply.status != 200:
        found.only_in_log[name] = f"HTTP {reply.status}" if reply.status else "no answer"
    elif not (text := read_text(reply.body)):
        found.only_in_log[name] = "no text on the page"
    elif last_hash(source) in fingerprints(reply.body):
        found.unchanged += 1
    elif gone := [where for where, quote in quotes if not is_quoted(quote, text)]:
        found.quotes_gone[name] = list(dict.fromkeys(gone))
    elif quotes:
        found.pages_changed.append(name)
    else:
        found.only_in_log[name] = "new words, but we quote nothing from it"


# --- The report ----------------------------------------------------------------------------------


def write_issue(found: Findings, urls: dict[str, str]) -> str:
    """Empty if there's nothing to do. The same findings always give the same words."""
    lines = []
    if found.quotes_gone:
        lines += ["## Quotes that are gone", "", "Do these first: a fact may have changed.", ""]
        for name, places in found.quotes_gone.items():
            lines += [f"- [{name}]({urls[name]})", *(f"  - `{place}`" for place in places)]
        lines += [""]
    for title, advice, names in (
        ("Pages that are gone", "Find where each went, or another source.", found.pages_gone),
        ("Pages that refuse us", "Ask the owner for a copy.", found.refused),
        ("Pages with new words", "Every quote is still there.", found.pages_changed),
    ):
        if names:
            lines += [f"## {title}", "", advice, ""]
            lines += [*(f"- [{name}]({urls[name]})" for name in names), ""]
    if lines:
        lines += ["What to do is in `research/README.md`. The next check updates this list."]
    return "\n".join(lines)


def write_summary(found: Findings) -> str:
    """For the log of the run."""
    first = f"{found.unchanged} unchanged, {found.to_do()} to look at"
    return "\n".join([first, *(f"- {name}: {why}" for name, why in found.only_in_log.items())])


def main(arguments: list[str]) -> int:
    if not arguments:
        print("Usage: python -m scripts.check_sources <report.md> [SRC-ID ...]")
        return 1
    found = check(RESEARCH, only=frozenset(arguments[1:]))
    urls = {source["id"]: source["url"] for source in load(RESEARCH / "sources.yaml")["sources"]}
    Path(arguments[0]).write_text(write_issue(found, urls), encoding="utf-8")
    print(write_summary(found))
    return 0 if found.unchanged + len(found.pages_changed) > 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
