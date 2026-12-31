"""Validate the research registers and scheme records in research/.

Rules, question fields and fixed lists are checked with the app's own models, so CI and the API
can't disagree about what's allowed. The checks here are the ones that compare files with each
other, and the ones from ADRs 0004 to 0010. It does NOT fetch sources, so it can't confirm that a
quote is still on its page: that's Claude's source check.

Usage (from the repository root, with backend/ installed):
python backend/scripts/validate_research.py
Exit code 0 means valid; 1 means errors (listed one per line).
"""

from __future__ import annotations

import datetime as dt
import re
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.core.vocabulary import (
    AmountType,
    Basis,
    BenefitType,
    Category,
    CheckChange,
    Checker,
    Currency,
    Frequency,
    Jurisdiction,
    MissingReason,
    OrgType,
    PaidTo,
    PublicationStatus,
    RelationType,
    VerificationStatus,
    WiderJurisdiction,
    YearBasis,
)
from app.eligibility.rules import parse_rule
from app.profile.fields import FIELDS, misuse

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"

# The safe loader, written in C where PyYAML was built with it: the same rules, much faster.
SAFE_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

MARKERS = set(MissingReason)  # ADR 0004
FACT_KEYS = ("source", "locator", "quote")
AMOUNT_ENUMS = {
    "currency": Currency,
    "amount_type": AmountType,
    "paid_to": PaidTo,
    "frequency": Frequency,
    "benefit_type": BenefitType,
}
# Lists that only the research files use, so the app and the database don't have them.
TRIAGE = {"discovered", "researching", "recorded", "dropped"}
QUESTION_STATUS = {"open", "answered", "resolved"}
GEO_VERDICTS = {"stated", "open_to_all", "conditional", "unclear", "excluded"}
GEO_ELIGIBLE = {"stated", "open_to_all", "conditional"}

errors: list[str] = []


def err(where: str, message: str) -> None:
    errors.append(f"{where}: {message}")


def load(path: Path) -> Any:
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=SAFE_LOADER)  # noqa: S506
    except (OSError, yaml.YAMLError) as exc:
        err(str(path.relative_to(ROOT)), f"cannot be read as YAML ({exc.__class__.__name__})")
        return None


def listed(value: Any) -> list:
    """The list itself, or an empty list when the field holds a missing-value marker."""
    return value if isinstance(value, list) else []


def is_date(value: Any) -> bool:
    return isinstance(value, dt.date)


def walk(value: Any, path: str = "") -> Iterator[tuple[str, Any, Any, Any]]:
    """Yield (path, key, value, parent) for every mapping entry and list item."""
    if isinstance(value, dict):
        for key, child in value.items():
            yield path, key, child, value
            yield from walk(child, f"{path}.{key}" if path else str(key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield path, index, child, value
            yield from walk(child, f"{path}[{index}]")


SHOWN_TO_STUDENTS = {
    "description",
    "plain_english",
    "calculation_note",
    "amounts_note",
    "method",
    "required_documents",
    "closes_rule",
    "late_applications",
    "apply_early_note",
    "other_funding_note",
}


def check_values(where: str, data: Any) -> None:
    """No blank anywhere (ADR 0004: use a marker instead), safe links, and no id a student sees."""
    for path, key, value, _ in walk(data):
        if value is None or (isinstance(value, str) and not value.strip()):
            err(where, f"blank value at {path}.{key}" if path else f"blank value at {key}")
        # These become links on the website, and a link can also run code (`javascript:`).
        is_link = key in ("url", "official_url") and value not in MARKERS
        if is_link and not re.match(r"https://[a-z0-9.-]+(/|$)", str(value)):
            err(where, f"{key} must be an https:// address")
        if key in SHOWN_TO_STUDENTS and re.search(r"\b(Q-\d|SCH-)", str(value)):
            err(where, f"{key} is shown to students, so don't use one of our own ids in it")


def check_fact(where: str, fact: dict, source_ids: set[str]) -> None:
    for key in FACT_KEYS:
        if not fact.get(key):
            err(where, f"missing {key}")
    if fact.get("source") and fact["source"] not in source_ids:
        err(where, f"unknown source {fact['source']}")


def unique(where: str, items: list[dict], key: str = "id") -> set[str]:
    seen: set[str] = set()
    for item in items:
        value = item.get(key)
        if value in seen:
            err(where, f"duplicate {key} {value}")
        seen.add(value)
    return seen


def check_enum(where: str, name: str, value: Any, allowed: Iterable[str]) -> None:
    allowed = sorted(allowed)
    if value not in allowed:
        err(where, f"{name} must be one of {', '.join(allowed)}, not {value!r}")


# ------------------------------------------------------------------ registers
def check_organisations() -> set[str]:
    data = load(RESEARCH / "organisations.yaml") or {}
    items = data.get("organisations", [])
    check_values("organisations.yaml", data)
    ids = unique("organisations.yaml", items)
    unique("organisations.yaml", items, "name")
    for o in items:
        w = f"organisations.yaml {o.get('id')}"
        if not re.fullmatch(r"ORG-[A-Z0-9]+(-[A-Z0-9]+)*", str(o.get("id"))):
            err(w, "id must look like ORG-<SHORT>")
        check_enum(w, "org_type", o.get("org_type"), OrgType)
        check_enum(w, "jurisdiction", o.get("jurisdiction"), WiderJurisdiction)
    return ids


def check_changes(where: str, checks: list[dict]) -> None:
    """ADR 0007: a changed hash must say whether the facts changed."""
    seen: set[tuple] = set()
    previous: dict[Any, str] = {}
    for c in sorted(checks, key=lambda c: str(c.get("date"))):
        key = (c.get("date"), c.get("by"))
        if key in seen:
            err(where, f"two checks by {key[1]} on {key[0]}; keep one per day")
        seen.add(key)
        if "change" in c:
            check_enum(where, "change", c["change"], CheckChange)
        if c.get("by") == "claude":
            before = previous.get(c.get("via"))
            if before and before != c.get("content_hash") and "change" not in c:
                err(where, f"the hash changed on {c.get('date')}; say so with `change`")
            previous[c.get("via")] = c.get("content_hash")


def check_sources(org_ids: set[str]) -> dict[str, dict]:
    data = load(RESEARCH / "sources.yaml") or {}
    items = data.get("sources", [])
    check_values("sources.yaml", data)
    unique("sources.yaml", items)
    unique("sources.yaml", items, "url")
    for s in items:
        w = f"sources.yaml {s.get('id')}"
        if not re.fullmatch(r"SRC-[A-Z0-9]+(-[A-Z0-9]+)*", str(s.get("id"))):
            err(w, "id must look like SRC-<ORG>-<SHORT>")
        if s.get("organisation") not in org_ids:
            err(w, f"unknown organisation {s.get('organisation')}")
        check_changes(w, s.get("checks", []) or [])
        if s.get("tier") not in (1, 2, 3):
            err(w, "tier must be 1, 2 or 3")
        for key in ("title", "organisation", "url", "jurisdiction", "source_type"):
            if key not in s:
                err(w, f"missing {key}")
        pub = s.get("publication_date")
        if not (is_date(pub) or pub in MARKERS):
            err(w, "publication_date must be a date or a missing-value marker")
        for c in s.get("checks", []) or []:
            if not is_date(c.get("date")) or c.get("by") not in list(Checker):
                err(w, "each check needs a date and by: claude or owner")
            elif c["by"] == "claude" and not str(c.get("content_hash", "")).startswith("sha256:"):
                err(w, "a claude check needs a sha256 content_hash")
    return {s.get("id"): s for s in items}


def check_questions(source_ids: set[str]) -> dict[str, dict]:
    data = load(RESEARCH / "questions.yaml") or {}
    items = data.get("questions", [])
    check_values("questions.yaml", data)
    unique("questions.yaml", items)
    for q in items:
        w = f"questions.yaml {q.get('id')}"
        if not re.fullmatch(r"Q-\d{3}", str(q.get("id"))):
            err(w, "id must look like Q-001")
        status = q.get("status")
        if status not in QUESTION_STATUS:
            err(w, f"status must be one of {sorted(QUESTION_STATUS)}")
        if not isinstance(q.get("blocking"), bool):
            err(w, "blocking must be true or false")
        if status in ("answered", "resolved"):
            for key in ("answer", "answer_source", "answered"):
                if key not in q:
                    err(w, f"{status} question needs {key}")
        reviewed = q.get("reviewed_by") in list(Checker) and is_date(q.get("resolved"))
        if status == "resolved" and not reviewed:
            err(w, "a resolved question needs reviewed_by: claude or owner, and a resolved date")
        if q.get("answer_source") and q["answer_source"] not in source_ids:
            err(w, f"unknown answer_source {q['answer_source']}")
        for f in q.get("findings", []) or []:
            if f.get("source") not in source_ids:
                err(w, f"finding has unknown source {f.get('source')}")
    return {q.get("id"): q for q in items}


def check_inventory(source_ids: set[str]) -> dict[str, dict]:
    data = load(RESEARCH / "inventory.yaml") or {}
    items = data.get("schemes", [])
    check_values("inventory.yaml", data)
    unique("inventory.yaml", items)
    for s in items:
        w = f"inventory.yaml {s.get('id')}"
        if s.get("triage_status") not in TRIAGE:
            err(w, f"triage_status must be one of {sorted(TRIAGE)}")
        check_enum(w, "category", s.get("category"), Category)
        check_enum(w, "benefit_type", s.get("benefit_type"), BenefitType)
        check_enum(w, "jurisdiction", s.get("jurisdiction"), Jurisdiction)
        primary = s.get("primary_source")
        if primary not in MARKERS and primary not in source_ids:
            err(w, f"unknown primary_source {primary}")
        folder = RESEARCH / "schemes" / str(s.get("id", "")).lower()
        if s.get("triage_status") == "recorded" and not (folder / "scheme.yaml").exists():
            err(w, f"recorded, but {folder.relative_to(ROOT)}/scheme.yaml doesn't exist")
    return {s.get("id"): s for s in items}


def check_item_value(where: str, value: Any, source_ids: set[str], question_ids: set[str]) -> None:
    """A checklist value is a marker, or a mapping that cites a source."""
    if isinstance(value, str):
        if value not in MARKERS:
            err(where, "must be a missing-value marker or a mapping with a source")
        elif value == "unknown":
            err(where, "'unknown' must be a mapping with a question (ADR 0004)")
    elif isinstance(value, dict):
        if value.get("status") == "unknown":
            if value.get("question") not in question_ids:
                err(where, "'unknown' must link an existing question")
        else:
            check_fact(where, value, source_ids)
    else:
        err(where, "must be a missing-value marker or a mapping with a source")


def check_institutions(
    source_ids: set[str], question_ids: set[str], scheme_ids: set[str], org_ids: set[str]
) -> None:
    path = RESEARCH / "institutions.yaml"
    if not path.exists():
        return
    data = load(path) or {}
    check_values("institutions.yaml", data)
    items = data.get("checklist_items", [])
    institutions = data.get("institutions", [])
    unique("institutions.yaml", institutions)
    for inst in institutions:
        w = f"institutions.yaml {inst.get('id')}"
        if not re.fullmatch(r"INST-(ROI|NI)-[A-Z0-9]+", str(inst.get("id"))):
            err(w, "id must look like INST-<ROI|NI>-<SHORT>")
        for key in ("provider_type", "publicly_funded"):
            if key not in inst:
                err(w, f"missing {key}")
        check_enum(w, "jurisdiction", inst.get("jurisdiction"), Jurisdiction)
        if inst.get("organisation") not in org_ids:
            err(w, f"unknown organisation {inst.get('organisation')}")
        check_item_value(
            f"{w} publicly_funded", inst.get("publicly_funded"), source_ids, question_ids
        )
        checklist = inst.get("checklist") or {}
        if sorted(checklist) != sorted(items):
            err(w, "checklist must have exactly the items in checklist_items")
        for key, value in checklist.items():
            check_item_value(f"{w} checklist.{key}", value, source_ids, question_ids)
        participation = inst.get("participation")
        if isinstance(participation, list):
            for entry in participation:
                pw = f"{w} participation {entry.get('scheme')}"
                if entry.get("scheme") not in scheme_ids:
                    err(pw, "scheme isn't in inventory.yaml")
                if entry.get("participates") not in (True, False, "unknown"):
                    err(pw, "participates must be true, false or unknown")
                if entry.get("participates") == "unknown":
                    if entry.get("question") not in question_ids:
                        err(pw, "'unknown' must link an existing question")
                else:
                    check_fact(pw, entry, source_ids)
        elif participation not in MARKERS:
            err(w, "participation must be a list or a missing-value marker")


def check_award_screening(source_ids: set[str]) -> None:
    """Awards screened by geography. An unclear verdict must never count as eligible."""
    path = RESEARCH / "award_screening.yaml"
    if not path.exists():
        return
    data = load(path) or {}
    check_values("award_screening.yaml", data)
    awards = data.get("awards", [])
    unique("award_screening.yaml", awards)
    institutions = (load(RESEARCH / "institutions.yaml") or {}).get("institutions", [])
    known = {i.get("id") for i in institutions} | {"external"}
    for award in awards:
        w = f"award_screening.yaml {award.get('id')}"
        for key in ("id", "name", "level", "amount", "why"):
            if key not in award:
                err(w, f"missing {key}")
        if award.get("institution") not in known:
            err(w, "institution must be in institutions.yaml, or external")
        if award.get("level") not in {"ug", "pg", "ug_pg"} | MARKERS:
            err(w, "level must be ug, pg, ug_pg or a missing-value marker")
        verdicts = {award.get("ni"), award.get("roi")}
        if not verdicts <= GEO_VERDICTS:
            err(w, f"ni and roi must each be one of {sorted(GEO_VERDICTS)}")
        decision = award.get("decision")
        if decision not in {"include", "exclude", "needs_evidence"}:
            err(w, "decision must be include, exclude or needs_evidence")
        if decision == "include" and not verdicts & GEO_ELIGIBLE:
            err(w, "include needs NI or ROI students to be eligible (unclear doesn't count)")
        if decision == "exclude" and verdicts & GEO_ELIGIBLE:
            err(w, "exclude contradicts an eligible NI or ROI verdict")
        evidence = award.get("evidence") or []
        if not evidence:
            err(w, "needs at least one piece of evidence")
        for fact in evidence:
            check_fact(f"{w} evidence", fact, source_ids)


# ------------------------------------------------------------------ scheme records
def check_rule(where: str, rule: Any, source_ids: set[str]) -> list[str]:
    """Check one claimant's rule tree with the models the engine uses. Returns the ids in it."""
    try:
        parse_rule(rule)
    except ValidationError as exc:
        # One mistake can give several errors, one for each type a value may have.
        for label, message in dict.fromkeys(explain(rule, error) for error in exc.errors()):
            err(f"{where}/{label}" if label else where, message)
    ids = []
    for _, key, body, _ in walk({"rule": rule}):
        if key not in ("condition", "manual") or not isinstance(body, dict):
            continue
        ids.append(str(body.get("id")))
        w = f"{where}/{body.get('id')}"
        if key == "condition":
            for message in misuse(body):
                err(w, message)
        if body.get("note_source") and not body.get("note"):
            err(w, "a note_source needs a note")
        if body.get("note_source") and "SCH-" in str(body.get("note")):
            err(w, "this note is shown to students, so name the scheme and not its id")
        for quoted in (body, body.get("increase"), body.get("note_source")):
            source = quoted.get("source") if isinstance(quoted, dict) else None
            if isinstance(source, str) and source and source not in source_ids:
                err(w, f"unknown source {source}")
    return ids


def explain(rule: Any, error: Any) -> tuple[str, str]:
    """Pydantic's error as (which condition, what's wrong), in words that suit a YAML file."""
    here, label, key = rule, "", ""
    # The path also names the types Pydantic tried, which aren't in the file. Those are skipped.
    for part in error["loc"]:
        if isinstance(here, dict) and part in here:
            here, key = here[part], str(part)
        elif isinstance(here, list) and isinstance(part, int):
            here = here[part]
        if isinstance(here, dict) and "id" in here:
            label = str(here["id"])
    kind, last = error["type"], error["loc"][-1] if error["loc"] else ""
    if kind == "missing":
        return label, f"missing {last}"
    if kind == "extra_forbidden":
        return label, f"unknown key {last}"
    if kind == "value_error":
        return label, str(error["ctx"]["error"])
    if key == "value":
        return label, "value must be true or false, a whole number, text, or a list of these"
    if kind == "string_too_short" or here is None:
        return label, f"missing {key}"
    if key == "operator":
        return label, f"unknown operator {here}"
    if key == "increase":
        return label, "increase must have amount, for_each and evidence"
    if key == "amount":
        return label, "increase amount must be a whole number above 0"
    if kind == "literal_error":
        return label, f"{key} must be one of {error['ctx']['expected']}, not {here!r}"
    return label, f"{key}: {error['msg']}" if key else error["msg"]


def interpretations(v: dict) -> set[str]:
    """Every fact Claude had to interpret: a rule node's id, 'closing dates' or 'valid dates'."""
    found = {p["id"] for _, key, _, p in walk(v.get("rules")) if key == "id" and is_reading(p)}
    windows = (v.get("application") or {}).get("windows") or []
    if any(is_reading(window) for window in windows):
        found.add("closing dates")
    if is_reading(v.get("valid_source") or {}):
        found.add("valid dates")
    return found


def is_reading(fact: dict) -> bool:
    return fact.get("basis") == "interpretation"


def check_claude_verification(where: str, v: dict, sources: dict[str, dict]) -> None:
    """ADR 0010: Claude may verify, but only on tier-1 evidence and with each judgement written."""
    block = v["verification"]
    if not is_date(block.get("verified_on")):
        err(where, "verified_on must be a date")
    explained: set[str] = set()
    for judgement in block.get("judgements") or []:
        if not judgement.get("about") or not judgement.get("decision"):
            err(where, "each judgement needs about and decision")
        if not all(isinstance(name, str) for name in judgement.get("about") or []):
            err(where, "each about entry must be text (put quotes around one with a comma)")
        explained.update(judgement.get("about") or [])
    for fact in sorted(interpretations(v) - explained):
        err(where, f"interpretation '{fact}' needs a judgement (ADR 0010)")
    cited = {value for _, key, value, _ in walk(v) if key == "source"}
    for sid in sorted(cited | set(v.get("sources", []))):
        source = sources.get(sid, {})
        if source.get("tier") != 1:
            err(where, f"{sid} isn't tier 1, so it can't support a verified fact")
        checks = source.get("checks") or []
        # A published file is frozen, so there the admin page says it, and not a failing check.
        frozen = v.get("publication_status") in ("published", "archived")
        if checks and checks[-1].get("change") == "under_review" and not frozen:
            err(where, f"{sid} has a change still under_review")


def check_owner_block(where: str, block: Any, by_key: str, on_key: str) -> None:
    """ADR 0006: the owner decides; the block records who, when and their exact words."""
    if not isinstance(block, dict):
        err(where, "needs a block recording the owner's decision (ADR 0006)")
        return
    if block.get(by_key) != "owner":
        err(where, f"{by_key} must be owner" + (" or claude" if by_key == "verified_by" else ""))
    if not is_date(block.get(on_key)):
        err(where, f"{on_key} must be a date")
    recorded_by = block.get("recorded_by")
    if recorded_by not in list(Checker):
        err(where, "recorded_by must be claude or owner")
    if recorded_by == "claude" and not block.get("owner_confirmation"):
        err(where, "recorded_by: claude needs the owner's confirmation, copied exactly")


def split_name(path: Path) -> tuple[str, int]:
    """The year, and which file of that year it is: 2026-27.yaml is 1, and 2026-27.2.yaml is 2."""
    year, _, number = path.stem.partition(".")
    return year, int(number) if re.fullmatch(r"[1-9]\d*", number) else 1


def files_by_year(folder: Path) -> dict[str, list[tuple[Path, dict]]]:
    """A scheme's version files, oldest first. Each one after the first corrects the one before."""
    years: dict[str, list[tuple[Path, dict]]] = {}
    paths = [path for path in folder.glob("*.yaml") if path.name != "scheme.yaml"]
    for path in sorted(paths, key=split_name):
        years.setdefault(split_name(path)[0], []).append((path, load(path)))
    return years


def in_use(files: list[tuple[Path, dict]]) -> dict:
    """The one record of a year that goes into the database: what students see, or else the newest.

    So a correction can be drafted and checked while the published record stays up.
    """
    published = [v for _, v in files if v.get("publication_status") == "published"]
    return published[-1] if published else files[-1][1]


def check_corrections(files: list[tuple[Path, dict]]) -> None:
    """A published file is frozen (ADR 0004), so 2026-27.2.yaml corrects 2026-27.yaml."""
    for position, (path, v) in enumerate(files):
        where = str(path.relative_to(ROOT))
        if not isinstance(v, dict):
            return
        number = position + 1
        year = split_name(path)[0]
        if path.stem != (year if number == 1 else f"{year}.{number}"):
            err(where, f"the files of one year are {year}.yaml, {year}.2.yaml, {year}.3.yaml...")
        if (number > 1) != bool(v.get("change_summary")):
            err(where, "a correction, and only a correction, needs a change_summary")
        if number > 1 and files[position - 1][1].get("publication_status") == "unpublished":
            err(where, f"{files[position - 1][0].name} isn't published, so correct that file")
    if sum(v.get("publication_status") == "published" for _, v in files) > 1:
        err(str(files[-1][0].relative_to(ROOT)), "archive the old file when you publish this one")


def check_year(where: str, path: Path, v: dict, year_basis: Any) -> None:
    """The version has the year its scheme uses, and the file is named after it."""
    other = {"academic_year": "tax_year", "tax_year": "academic_year"}.get(year_basis)
    if other is None:
        return  # reported on scheme.yaml
    year = str(v.get(year_basis))
    pattern = r"\d{4}" if year_basis == "tax_year" else r"\d{4}-\d{2}"
    if not re.fullmatch(pattern, year) or split_name(path)[0] != year:
        err(where, f"{year_basis} must be a year that matches the file name")
    if v.get(other) != "not_applicable":
        err(where, f"{other} must be not_applicable")


def in_order(where: str, start: Any, end: Any, label: str) -> None:
    for value in (start, end):
        if not is_date(value) and value not in MARKERS:
            err(where, f"{label}: {value!r} must be a date or a missing-value marker")
    if is_date(start) and is_date(end) and start > end:
        err(where, f"{label}: the end date is before the start date")


def check_dates_and_amounts(where: str, v: dict) -> None:
    in_order(where, v.get("valid_from"), v.get("valid_to"), "valid dates")
    windows = (v.get("application") or {}).get("windows") or []
    if not windows:
        err(where, "application needs at least one window")
    unique(f"{where} windows", windows, "applies_to")
    for w in windows:
        in_order(where, w.get("opens"), w.get("closes"), f"window '{w.get('applies_to')}'")
        automatic = w.get("opens") == w.get("closes") == "not_applicable"
        if automatic != (w.get("applies_to") == "No application needed"):  # the site says so too
            err(where, "'No application needed' and dates that are both not_applicable go together")
    if v.get("amounts") in ("not_stated", "not_applicable"):
        if not v.get("amounts_note"):
            err(where, "a version with no amounts needs an amounts_note saying why")
    elif not isinstance(v.get("amounts"), list) or not v["amounts"]:
        err(where, "amounts must be a list, or not_stated / not_applicable with an amounts_note")
    periods: dict[str, list[tuple]] = {}
    for a in listed(v.get("amounts")):
        name = a.get("component")
        for key, allowed in AMOUNT_ENUMS.items():
            check_enum(f"{where} amount '{name}'", key, a.get(key), allowed)
        start, end = a.get("effective_from"), a.get("effective_to")
        if not (is_date(start) and is_date(end)):
            err(where, f"amount '{name}' needs effective_from and effective_to dates")
            continue
        in_order(where, start, end, f"amount '{name}'")
        if any(start <= e and s <= end for s, e in periods.get(name, [])):
            err(where, f"amount '{name}' has overlapping periods")
        periods.setdefault(name, []).append((start, end))


def check_version(
    path: Path,
    v: Any,
    scheme: dict,
    sources: dict[str, dict],
    questions: dict[str, dict],
    recorded: set[str],
) -> None:
    scheme_id = scheme.get("id", "")
    w = str(path.relative_to(ROOT))
    if not isinstance(v, dict):
        return
    check_values(w, v)
    check_year(w, path, v, scheme.get("year_basis"))
    check_dates_and_amounts(w, v)
    source_ids = set(sources)
    if v.get("scheme") != scheme_id:
        err(w, f"scheme must be {scheme_id}")
    vstatus, pstatus = v.get("verification_status"), v.get("publication_status")
    check_enum(w, "verification_status", vstatus, VerificationStatus)
    check_enum(w, "publication_status", pstatus, PublicationStatus)
    for sid in v.get("sources", []):
        if sid not in source_ids:
            err(w, f"unknown source {sid}")
    for qid in v.get("questions", []):
        if qid not in questions:
            err(w, f"unknown question {qid}")

    for path_, key, value, parent in walk(v):
        if key == "quote" and isinstance(parent, dict) and not path_.startswith("rules"):
            check_fact(f"{w} {path_}", parent, source_ids)
            check_enum(f"{w} {path_}", "basis", parent.get("basis", "official"), Basis)
        if value == "unknown" and not (
            parent.get("question") or parent.get("questions") if isinstance(parent, dict) else False
        ):
            err(w, f"'unknown' at {path_}.{key} must link a question (ADR 0004)")

    for amount in listed(v.get("amounts")):
        check_fact(f"{w} amount '{amount.get('component')}'", amount, source_ids)

    claimants = [r.get("claimant") for r in v.get("rules", [])]
    if len(claimants) != len(set(claimants)):
        err(w, "one rule tree per claimant (approved 22 Dec)")
    if set(claimants) != set(scheme.get("claimants") or []):
        err(w, "the rules must cover exactly the claimants in scheme.yaml")
    ids: list[str] = []
    for r in v.get("rules", []):
        ids += check_rule(f"{w} [{r.get('claimant')}]", r.get("rule"), source_ids)
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        err(w, f"condition ids must be unique within a version: {sorted(dupes)}")

    # ADR 0005: Claude's second check (a later date) or an owner check, for every source.
    if vstatus in ("awaiting_verification", "verified"):
        for sid in v.get("sources", []):
            checks = sources.get(sid, {}).get("checks", []) or []
            claude_dates = {c.get("date") for c in checks if c.get("by") == "claude"}
            if len(claude_dates) < 2 and not any(c.get("by") == "owner" for c in checks):
                err(w, f"{vstatus} needs Claude's second check (or an owner check) of {sid}")

    # ADR 0004, 0006 and 0010
    if vstatus == "verified":
        block = v.get("verification")
        if isinstance(block, dict) and block.get("verified_by") == "claude":
            check_claude_verification(f"{w} verification", v, sources)
        else:
            check_owner_block(f"{w} verification", block, "verified_by", "verified_on")
        for qid in v.get("questions", []):
            q = questions.get(qid, {})
            if q.get("blocking") and q.get("status") != "resolved":
                err(w, f"verified with unresolved blocking question {qid}")
        if any(value == "not_researched" for _, _, value, _ in walk(v)):
            err(w, "a verified version may not contain not_researched (ADR 0004)")
    if pstatus in ("published", "archived"):
        if vstatus != "verified":
            err(w, "published requires verified (ADR 0004)")
        check_owner_block(f"{w} publication", v.get("publication"), "published_by", "published_on")
        if not any(sources.get(s, {}).get("tier") == 1 for s in v.get("sources", [])):
            err(w, "published requires at least one tier-1 source")
        for rel in scheme.get("relationships", []):
            if rel.get("related_scheme") not in recorded:
                err(w, f"published, but related scheme {rel.get('related_scheme')} has no record")


def check_schemes(
    sources: dict[str, dict],
    questions: dict[str, dict],
    inventory: dict[str, dict],
    org_ids: set[str],
) -> None:
    recorded = {p.parent.name.upper() for p in (RESEARCH / "schemes").glob("*/scheme.yaml")}
    for folder in sorted((RESEARCH / "schemes").glob("*/")):
        w = str(folder.relative_to(ROOT))
        scheme_file = folder / "scheme.yaml"
        if not scheme_file.exists():
            err(w, "missing scheme.yaml")
            continue
        scheme = load(scheme_file) or {}
        check_values(f"{w}/scheme.yaml", scheme)
        scheme_id = scheme.get("id", "")
        if str(scheme_id).lower() != folder.name:
            err(f"{w}/scheme.yaml", f"id {scheme_id} doesn't match the folder name")
        if scheme_id not in inventory:
            err(f"{w}/scheme.yaml", f"{scheme_id} isn't in inventory.yaml")
        w_scheme = f"{w}/scheme.yaml"
        if scheme.get("organisation") not in org_ids:
            err(w_scheme, f"unknown organisation {scheme.get('organisation')}")
        check_enum(w_scheme, "category", scheme.get("category"), Category)
        check_enum(w_scheme, "benefit_type", scheme.get("benefit_type"), BenefitType)
        check_enum(w_scheme, "jurisdiction", scheme.get("jurisdiction"), Jurisdiction)
        check_enum(w_scheme, "year_basis", scheme.get("year_basis"), YearBasis)
        for rel in scheme.get("relationships", []):
            check_enum(w_scheme, "relationship type", rel.get("type"), RelationType)
            if rel.get("related_scheme") not in inventory:
                err(w_scheme, f"related scheme {rel.get('related_scheme')} isn't in inventory.yaml")
        for _, key, _, parent in walk(scheme):
            if key == "quote":
                check_fact(f"{w}/scheme.yaml", parent, set(sources))
        for files in files_by_year(folder).values():
            for version, record in files:
                check_version(version, record, scheme, sources, questions, recorded)
            check_corrections(files)


def main() -> int:
    org_ids = check_organisations()
    sources = check_sources(org_ids)
    questions = check_questions(set(sources))
    inventory = check_inventory(set(sources))
    check_institutions(set(sources), set(questions), set(inventory), org_ids)
    check_award_screening(set(sources))
    check_schemes(sources, questions, inventory, org_ids)
    if errors:
        print(f"{len(errors)} problem(s) found:")
        for line in errors:
            print(f"  - {line}")
        return 1
    versions = len([p for p in (RESEARCH / "schemes").glob("*/*.yaml") if p.name != "scheme.yaml"])
    institutions = (
        (load(RESEARCH / "institutions.yaml") or {}).get("institutions", [])
        if (RESEARCH / "institutions.yaml").exists()
        else []
    )
    print(
        f"research/ is valid: {len(org_ids)} organisations, {len(sources)} sources, "
        f"{len(questions)} questions, "
        f"{len(FIELDS)} rule fields, "
        f"{len(inventory)} schemes in the inventory, {len(institutions)} institutions, "
        f"{versions} version files"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
