"""Validate the research registers and scheme records in research/.

An early, interim version of the Week 2 validator (brought forward on 22 Dec 2026 for CI).
It checks the shapes in docs/database.md, the fields in docs/fields.md and the rules in ADRs
0004 to 0010. It does NOT fetch sources, so it can't confirm that a quote is still on its page:
that's Claude's source check.

Usage (from the repository root):  python backend/scripts/validate_research.py
Exit code 0 means valid; 1 means errors (listed one per line).
"""

from __future__ import annotations

import datetime as dt
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"

# The safe loader, written in C where PyYAML was built with it: the same rules, much faster.
SAFE_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

MARKERS = {"not_researched", "unknown", "not_stated", "not_applicable"}  # ADR 0004
TRIAGE = {"discovered", "researching", "recorded", "dropped"}
VERIFICATION = {"researching", "awaiting_verification", "verified"}
PUBLICATION = {"unpublished", "published", "archived"}
QUESTION_STATUS = {"open", "answered", "resolved"}
BASIS = {"official", "interpretation"}
GEO_VERDICTS = {"stated", "open_to_all", "conditional", "unclear", "excluded"}
GEO_ELIGIBLE = {"stated", "open_to_all", "conditional"}
ORDER_OPERATORS = {"less_than", "less_than_or_equal", "greater_than", "greater_than_or_equal"}
LIST_OPERATORS = {"in", "not_in"}
OPERATORS = (
    {"equals", "not_equals"} | ORDER_OPERATORS | LIST_OPERATORS
)  # docs/eligibility-engine.md
MANUAL_KINDS = {"check", "exception"}  # ADR 0008
CHECKERS = {"claude", "owner"}
FACT_KEYS = ("source", "locator", "quote")
# Fixed lists from docs/database.md
JURISDICTIONS = {"ROI", "NI"}
ORG_TYPES = {
    "government_department",
    "government_body",
    "regulator",
    "university",
    "charity",
    "media",
}
CATEGORIES = {
    "government_grant",
    "government_loan",
    "tax_relief",
    "hardship",
    "bursary",
    "scholarship",
    "disability",
    "accommodation",
    "charitable",
}
BENEFIT_TYPES = {
    "grant",
    "loan",
    "scholarship",
    "tax_credit",
    "tax_relief",
    "fee_payment",
    "service",
}
AMOUNT_ENUMS = {
    "currency": {"EUR", "GBP"},
    "amount_type": {"exact", "up_to"},
    "paid_to": {"student", "claimant", "institution"},
    "frequency": {"per_tax_year", "per_academic_year"},
    "benefit_type": BENEFIT_TYPES,
}
RELATION_TYPES = {"excludes_if_eligible", "stacks_with", "counts_as_income_for"}
CHANGES = {"none_to_facts", "facts_changed", "under_review"}  # ADR 0007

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


def check_no_blanks(where: str, data: Any) -> None:
    """ADR 0004: a blank or null value is always invalid. Use a marker instead."""
    for path, key, value, _ in walk(data):
        if value is None or (isinstance(value, str) and not value.strip()):
            err(where, f"blank value at {path}.{key}" if path else f"blank value at {key}")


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


def check_enum(where: str, name: str, value: Any, allowed: set[str]) -> None:
    if value not in allowed:
        err(where, f"{name} must be one of {sorted(allowed)}, not {value!r}")


def load_fields() -> dict[str, tuple[str, set[str]]]:
    """Read the field registry table in docs/fields.md: name -> (type, allowed values)."""
    fields: dict[str, tuple[str, set[str]]] = {}
    text = (ROOT / "docs" / "fields.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"`\w+`", cells[0]):
            name = cells[0].strip("`")
            if name in fields:
                err("fields.md", f"duplicate field {name}")
            if cells[1] not in ("enum", "boolean", "integer", "money"):
                err("fields.md", f"{name}: unknown type {cells[1]}")
            allowed = set(re.findall(r"`(\w+)`", cells[2]))
            if cells[1] == "money" and allowed not in ({"EUR"}, {"GBP"}):
                err("fields.md", f"{name}: a money field needs one currency, `EUR` or `GBP`")
            fields[name] = (cells[1], allowed)
    if not fields:
        err("fields.md", "no fields found; has the table format changed?")
    return fields


def is_whole(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def check_increase(
    where: str, body: dict, fields: dict[str, tuple[str, set[str]]], source_ids: set[str]
) -> None:
    """ADR 0009: a money limit that grows with a whole-number answer."""
    increase = body["increase"]
    if not isinstance(increase, dict):
        err(where, "increase must have amount, for_each and evidence")
        return
    if fields.get(body.get("field"), ("",))[0] != "money" or body.get("operator") not in (
        "less_than",
        "less_than_or_equal",
    ):
        err(where, "increase only works on an upper limit for a money field")
    if not is_whole(increase.get("amount")) or increase["amount"] <= 0:
        err(where, "increase amount must be a whole number above 0")
    if fields.get(increase.get("for_each"), ("",))[0] != "integer":
        err(where, "increase for_each must be a whole-number field in docs/fields.md")
    check_fact(f"{where} increase", increase, source_ids)


def check_field_use(where: str, body: dict, fields: dict[str, tuple[str, set[str]]]) -> None:
    """R5: a typo in a rule must fail here, not become UNKNOWN for every student."""
    name = body.get("field")
    if name not in fields:
        err(where, f"field {name} isn't in docs/fields.md")
        return
    kind, allowed = fields[name]
    value, operator = body.get("value"), body.get("operator")
    if operator in LIST_OPERATORS and not (isinstance(value, list) and value):
        err(where, f"operator {operator} needs a list")
        return
    if operator not in LIST_OPERATORS and isinstance(value, list):
        err(where, f"operator {operator} needs a single value")
        return
    if operator in ORDER_OPERATORS and kind not in ("integer", "money"):
        err(where, f"operator {operator} only works on numbers, and {name} is {kind}")
    if kind == "money" and operator not in ORDER_OPERATORS:
        err(where, f"{name} is a band of money, so it can't use {operator} (ADR 0009)")
    for item in value if isinstance(value, list) else [value]:
        if kind == "enum" and item not in allowed:
            err(where, f"{item!r} isn't an allowed value of {name}")
        if kind == "boolean" and not isinstance(item, bool):
            err(where, f"{name} needs true or false, not {item!r}")
        if kind in ("integer", "money") and not is_whole(item):
            err(where, f"{name} needs a whole number, not {item!r}")


# ------------------------------------------------------------------ registers
def check_organisations() -> set[str]:
    data = load(RESEARCH / "organisations.yaml") or {}
    items = data.get("organisations", [])
    check_no_blanks("organisations.yaml", data)
    ids = unique("organisations.yaml", items)
    unique("organisations.yaml", items, "name")
    for o in items:
        w = f"organisations.yaml {o.get('id')}"
        if not re.fullmatch(r"ORG-[A-Z0-9]+(-[A-Z0-9]+)*", str(o.get("id"))):
            err(w, "id must look like ORG-<SHORT>")
        check_enum(w, "org_type", o.get("org_type"), ORG_TYPES)
        check_enum(w, "jurisdiction", o.get("jurisdiction"), JURISDICTIONS | {"UK"})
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
            check_enum(where, "change", c["change"], CHANGES)
        if c.get("by") == "claude":
            before = previous.get(c.get("via"))
            if before and before != c.get("content_hash") and "change" not in c:
                err(where, f"the hash changed on {c.get('date')}; say so with `change`")
            previous[c.get("via")] = c.get("content_hash")


def check_sources(org_ids: set[str]) -> dict[str, dict]:
    data = load(RESEARCH / "sources.yaml") or {}
    items = data.get("sources", [])
    check_no_blanks("sources.yaml", data)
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
            if not is_date(c.get("date")) or c.get("by") not in CHECKERS:
                err(w, "each check needs a date and by: claude or owner")
            elif c["by"] == "claude" and not str(c.get("content_hash", "")).startswith("sha256:"):
                err(w, "a claude check needs a sha256 content_hash")
    return {s.get("id"): s for s in items}


def check_questions(source_ids: set[str]) -> dict[str, dict]:
    data = load(RESEARCH / "questions.yaml") or {}
    items = data.get("questions", [])
    check_no_blanks("questions.yaml", data)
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
        reviewed = q.get("reviewed_by") in CHECKERS and is_date(q.get("resolved"))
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
    check_no_blanks("inventory.yaml", data)
    unique("inventory.yaml", items)
    for s in items:
        w = f"inventory.yaml {s.get('id')}"
        if s.get("triage_status") not in TRIAGE:
            err(w, f"triage_status must be one of {sorted(TRIAGE)}")
        check_enum(w, "category", s.get("category"), CATEGORIES)
        check_enum(w, "benefit_type", s.get("benefit_type"), BENEFIT_TYPES)
        check_enum(w, "jurisdiction", s.get("jurisdiction"), JURISDICTIONS)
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
    check_no_blanks("institutions.yaml", data)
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
        check_enum(w, "jurisdiction", inst.get("jurisdiction"), JURISDICTIONS)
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
    check_no_blanks("award_screening.yaml", data)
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
def check_rule_node(
    where: str,
    node: Any,
    source_ids: set[str],
    ids: list[str],
    fields: dict[str, tuple[str, set[str]]],
) -> None:
    if not isinstance(node, dict) or len(node) != 1:
        err(where, "each rule node must have exactly one of all/any/not/condition/manual")
        return
    kind, body = next(iter(node.items()))
    if kind in ("all", "any"):
        if not isinstance(body, list) or len(body) < 2:
            err(where, f"'{kind}' needs a list of at least 2 nodes")
            return
        for child in body:
            check_rule_node(f"{where}/{kind}", child, source_ids, ids, fields)
    elif kind == "not":
        check_rule_node(f"{where}/not", body, source_ids, ids, fields)
    elif kind in ("condition", "manual"):
        w = f"{where}/{body.get('id', '?')}"
        ids.append(body.get("id"))
        for key in ("id", "plain_english", "basis"):
            if not body.get(key):
                err(w, f"missing {key}")
        if body.get("basis") not in BASIS:
            err(w, f"basis must be one of {sorted(BASIS)}")
        check_fact(w, body, source_ids)
        if kind == "manual":
            check_enum(w, "kind", body.get("kind"), MANUAL_KINDS)
        if kind == "condition":
            for key in ("field", "operator", "value"):
                if key not in body:
                    err(w, f"missing {key}")
            if body.get("operator") not in OPERATORS:
                err(w, f"unknown operator {body.get('operator')}")
            check_field_use(w, body, fields)
            if "increase" in body:
                check_increase(w, body, fields, source_ids)
    else:
        err(where, f"unknown rule node '{kind}'")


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
        if checks and checks[-1].get("change") == "under_review":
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
    if recorded_by not in CHECKERS:
        err(where, "recorded_by must be claude or owner")
    if recorded_by == "claude" and not block.get("owner_confirmation"):
        err(where, "recorded_by: claude needs the owner's confirmation, copied exactly")


def check_year(where: str, path: Path, v: dict, year_basis: Any) -> None:
    """The version has the year its scheme uses, and the file is named after it."""
    other = {"academic_year": "tax_year", "tax_year": "academic_year"}.get(year_basis)
    if other is None:
        return  # reported on scheme.yaml
    year = str(v.get(year_basis))
    pattern = r"\d{4}" if year_basis == "tax_year" else r"\d{4}-\d{2}"
    if not re.fullmatch(pattern, year) or path.stem != year:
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
    scheme: dict,
    sources: dict[str, dict],
    questions: dict[str, dict],
    fields: dict[str, tuple[str, set[str]]],
    recorded: set[str],
) -> None:
    scheme_id = scheme.get("id", "")
    w = str(path.relative_to(ROOT))
    v = load(path)
    if not isinstance(v, dict):
        return
    check_no_blanks(w, v)
    check_year(w, path, v, scheme.get("year_basis"))
    check_dates_and_amounts(w, v)
    source_ids = set(sources)
    if v.get("scheme") != scheme_id:
        err(w, f"scheme must be {scheme_id}")
    vstatus, pstatus = v.get("verification_status"), v.get("publication_status")
    if vstatus not in VERIFICATION:
        err(w, f"verification_status must be one of {sorted(VERIFICATION)}")
    if pstatus not in PUBLICATION:
        err(w, f"publication_status must be one of {sorted(PUBLICATION)}")
    for sid in v.get("sources", []):
        if sid not in source_ids:
            err(w, f"unknown source {sid}")
    for qid in v.get("questions", []):
        if qid not in questions:
            err(w, f"unknown question {qid}")

    for path_, key, value, parent in walk(v):
        if key == "quote" and isinstance(parent, dict):
            check_fact(f"{w} {path_}", parent, source_ids)
            if parent.get("basis", "official") not in BASIS:
                err(w, f"{path_}: basis must be one of {sorted(BASIS)}")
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
        check_rule_node(f"{w} [{r.get('claimant')}]", r.get("rule"), source_ids, ids, fields)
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
    fields: dict[str, tuple[str, set[str]]],
) -> None:
    recorded = {p.parent.name.upper() for p in (RESEARCH / "schemes").glob("*/scheme.yaml")}
    for folder in sorted((RESEARCH / "schemes").glob("*/")):
        w = str(folder.relative_to(ROOT))
        scheme_file = folder / "scheme.yaml"
        if not scheme_file.exists():
            err(w, "missing scheme.yaml")
            continue
        scheme = load(scheme_file) or {}
        check_no_blanks(f"{w}/scheme.yaml", scheme)
        scheme_id = scheme.get("id", "")
        if str(scheme_id).lower() != folder.name:
            err(f"{w}/scheme.yaml", f"id {scheme_id} doesn't match the folder name")
        if scheme_id not in inventory:
            err(f"{w}/scheme.yaml", f"{scheme_id} isn't in inventory.yaml")
        w_scheme = f"{w}/scheme.yaml"
        if scheme.get("organisation") not in org_ids:
            err(w_scheme, f"unknown organisation {scheme.get('organisation')}")
        check_enum(w_scheme, "category", scheme.get("category"), CATEGORIES)
        check_enum(w_scheme, "benefit_type", scheme.get("benefit_type"), BENEFIT_TYPES)
        check_enum(w_scheme, "jurisdiction", scheme.get("jurisdiction"), JURISDICTIONS)
        check_enum(w_scheme, "year_basis", scheme.get("year_basis"), {"academic_year", "tax_year"})
        for rel in scheme.get("relationships", []):
            check_enum(w_scheme, "relationship type", rel.get("type"), RELATION_TYPES)
            if rel.get("related_scheme") not in inventory:
                err(w_scheme, f"related scheme {rel.get('related_scheme')} isn't in inventory.yaml")
        for _, key, _, parent in walk(scheme):
            if key == "quote":
                check_fact(f"{w}/scheme.yaml", parent, set(sources))
        for version in sorted(folder.glob("*.yaml")):
            if version.name != "scheme.yaml":
                check_version(version, scheme, sources, questions, fields, recorded)


def main() -> int:
    fields = load_fields()
    org_ids = check_organisations()
    sources = check_sources(org_ids)
    questions = check_questions(set(sources))
    inventory = check_inventory(set(sources))
    check_institutions(set(sources), set(questions), set(inventory), org_ids)
    check_award_screening(set(sources))
    check_schemes(sources, questions, inventory, org_ids, fields)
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
        f"{len(fields)} rule fields, "
        f"{len(inventory)} schemes in the inventory, {len(institutions)} institutions, "
        f"{versions} version files"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
