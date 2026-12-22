"""Validate the research registers and scheme records in research/.

An early, interim version of the Week 2 validator (brought forward on 22 Dec 2026 for CI).
It checks structure and the status rules in ADRs 0004, 0005 and 0006. It does NOT fetch
sources, so it can't confirm that a quote is still on its page: that's Claude's source check.

Usage (from the repository root):  python backend/scripts/validate_research.py
Exit code 0 means valid; 1 means errors (listed one per line).
"""

from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"

MARKERS = {"not_researched", "unknown", "not_stated", "not_applicable"}  # ADR 0004
TRIAGE = {"discovered", "researching", "recorded", "dropped"}
VERIFICATION = {"researching", "awaiting_verification", "verified"}
PUBLICATION = {"unpublished", "published", "archived"}
QUESTION_STATUS = {"open", "answered", "resolved"}
BASIS = {"official", "interpretation"}
GEO_VERDICTS = {"stated", "open_to_all", "conditional", "unclear", "excluded"}
GEO_ELIGIBLE = {"stated", "open_to_all", "conditional"}
OPERATORS = {
    "equals", "not_equals", "less_than", "less_than_or_equal", "greater_than",
    "greater_than_or_equal", "in", "not_in", "exists", "missing",
}
CHECKERS = {"claude", "owner"}
FACT_KEYS = ("source", "locator", "quote")

errors: list[str] = []


def err(where: str, message: str) -> None:
    errors.append(f"{where}: {message}")


def load(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        err(str(path.relative_to(ROOT)), f"cannot be read as YAML ({exc.__class__.__name__})")
        return None


def is_date(value: Any) -> bool:
    return isinstance(value, dt.date)


def walk(value: Any, path: str = ""):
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


# ------------------------------------------------------------------ registers
def check_sources() -> dict[str, dict]:
    data = load(RESEARCH / "sources.yaml") or {}
    items = data.get("sources", [])
    check_no_blanks("sources.yaml", data)
    unique("sources.yaml", items)
    for s in items:
        w = f"sources.yaml {s.get('id')}"
        if not re.fullmatch(r"SRC-[A-Z0-9]+(-[A-Z0-9]+)*", str(s.get("id"))):
            err(w, "id must look like SRC-<ORG>-<SHORT>")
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
        if status in ("answered", "resolved"):
            for key in ("answer", "answer_source", "answered"):
                if key not in q:
                    err(w, f"{status} question needs {key}")
        if status == "resolved" and (q.get("reviewed_by") != "owner" or not is_date(q.get("resolved"))):
            err(w, "a resolved question needs reviewed_by: owner and a resolved date")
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
        primary = s.get("primary_source")
        if primary not in MARKERS and primary not in source_ids:
            err(w, f"unknown primary_source {primary}")
        folder = RESEARCH / "schemes" / str(s.get("id", "")).lower()
        if s.get("triage_status") == "recorded" and not (folder / "scheme.yaml").exists():
            err(w, f"recorded, but {folder.relative_to(ROOT)}/scheme.yaml doesn't exist")
    return {s.get("id"): s for s in items}


def check_item_value(where: str, value: Any, source_ids: set[str],
                     question_ids: set[str]) -> None:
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


def check_institutions(source_ids: set[str], question_ids: set[str],
                       scheme_ids: set[str]) -> None:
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
        for key in ("name", "jurisdiction", "provider_type", "publicly_funded"):
            if key not in inst:
                err(w, f"missing {key}")
        check_item_value(f"{w} publicly_funded", inst.get("publicly_funded"), source_ids,
                         question_ids)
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
def check_rule_node(where: str, node: Any, source_ids: set[str], ids: list[str]) -> None:
    if not isinstance(node, dict) or len(node) != 1:
        err(where, "each rule node must have exactly one of all/any/not/condition/manual")
        return
    kind, body = next(iter(node.items()))
    if kind in ("all", "any"):
        if not isinstance(body, list) or len(body) < 2:
            err(where, f"'{kind}' needs a list of at least 2 nodes")
            return
        for child in body:
            check_rule_node(f"{where}/{kind}", child, source_ids, ids)
    elif kind == "not":
        check_rule_node(f"{where}/not", body, source_ids, ids)
    elif kind in ("condition", "manual"):
        w = f"{where}/{body.get('id', '?')}"
        ids.append(body.get("id"))
        for key in ("id", "plain_english", "basis"):
            if not body.get(key):
                err(w, f"missing {key}")
        if body.get("basis") not in BASIS:
            err(w, f"basis must be one of {sorted(BASIS)}")
        check_fact(w, body, source_ids)
        if kind == "condition":
            for key in ("field", "operator", "value"):
                if key not in body:
                    err(w, f"missing {key}")
            if body.get("operator") not in OPERATORS:
                err(w, f"unknown operator {body.get('operator')}")
    else:
        err(where, f"unknown rule node '{kind}'")


def check_owner_block(where: str, block: Any, by_key: str, on_key: str) -> None:
    """ADR 0006: the owner decides; the block records who, when and their exact words."""
    if not isinstance(block, dict):
        err(where, "needs a block recording the owner's decision (ADR 0006)")
        return
    if block.get(by_key) != "owner":
        err(where, f"{by_key} must be owner")
    if not is_date(block.get(on_key)):
        err(where, f"{on_key} must be a date")
    recorded_by = block.get("recorded_by")
    if recorded_by not in CHECKERS:
        err(where, "recorded_by must be claude or owner")
    if recorded_by == "claude" and not block.get("owner_confirmation"):
        err(where, "recorded_by: claude needs the owner's confirmation, copied exactly")


def check_version(path: Path, scheme_id: str, sources: dict[str, dict],
                  questions: dict[str, dict]) -> None:
    w = str(path.relative_to(ROOT))
    v = load(path)
    if not isinstance(v, dict):
        return
    check_no_blanks(w, v)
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
        if value == "unknown" and not (parent.get("question") or parent.get("questions")
                                       if isinstance(parent, dict) else False):
            err(w, f"'unknown' at {path_}.{key} must link a question (ADR 0004)")

    for amount in v.get("amounts", []):
        check_fact(f"{w} amount '{amount.get('component')}'", amount, source_ids)

    claimants = [r.get("claimant") for r in v.get("rules", [])]
    if len(claimants) != len(set(claimants)):
        err(w, "one rule tree per claimant (approved 22 Dec)")
    ids: list[str] = []
    for r in v.get("rules", []):
        check_rule_node(f"{w} [{r.get('claimant')}]", r.get("rule"), source_ids, ids)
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

    # ADR 0004 + 0006
    if vstatus == "verified":
        check_owner_block(f"{w} verification", v.get("verification"), "verified_by", "verified_on")
        if any(value == "not_researched" for _, _, value, _ in walk(v)):
            err(w, "a verified version may not contain not_researched (ADR 0004)")
    if pstatus in ("published", "archived"):
        if vstatus != "verified":
            err(w, "published requires verified (ADR 0004)")
        check_owner_block(f"{w} publication", v.get("publication"), "published_by", "published_on")
        if not any(sources.get(s, {}).get("tier") == 1 for s in v.get("sources", [])):
            err(w, "published requires at least one tier-1 source")
        for qid in v.get("questions", []):
            q = questions.get(qid, {})
            if q.get("blocking") and q.get("status") != "resolved":
                err(w, f"published with unresolved blocking question {qid}")


def check_schemes(sources: dict[str, dict], questions: dict[str, dict],
                  inventory: dict[str, dict]) -> None:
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
        for _, key, _, parent in walk(scheme):
            if key == "quote":
                check_fact(f"{w}/scheme.yaml", parent, set(sources))
        for version in sorted(folder.glob("*.yaml")):
            if version.name != "scheme.yaml":
                check_version(version, scheme_id, sources, questions)


def main() -> int:
    sources = check_sources()
    questions = check_questions(set(sources))
    inventory = check_inventory(set(sources))
    check_institutions(set(sources), set(questions), set(inventory))
    check_award_screening(set(sources))
    check_schemes(sources, questions, inventory)
    if errors:
        print(f"{len(errors)} problem(s) found:")
        for line in errors:
            print(f"  - {line}")
        return 1
    versions = len([p for p in (RESEARCH / "schemes").glob("*/*.yaml") if p.name != "scheme.yaml"])
    institutions = (load(RESEARCH / "institutions.yaml") or {}).get("institutions", []) \
        if (RESEARCH / "institutions.yaml").exists() else []
    print(f"research/ is valid: {len(sources)} sources, {len(questions)} questions, "
          f"{len(inventory)} schemes in the inventory, {len(institutions)} institutions, "
          f"{versions} version files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
