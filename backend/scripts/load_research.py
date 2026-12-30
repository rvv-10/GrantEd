"""Copy research/ into PostgreSQL. The YAML always decides the final state (ADR 0002).

Two halves: `read_research` turns the files into rows and touches no database, then `load` writes
the rows. Everything is one transaction, so a failure leaves the database exactly as it was.

Usage, from backend/ with GRANTED_ENVIRONMENT and GRANTED_DATABASE_URL set, after
`alembic upgrade head`:  python -m scripts.load_research
Exit code 0 means loaded; 1 means nothing was changed.
"""

import datetime as dt
import json
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

from sqlalchemy import Connection, Table, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import DBAPIError

from app.core.database import make_engine
from app.core.settings import ConfigurationError, load_settings
from app.core.vocabulary import MissingReason
from app.eligibility.rules import parse_rule
from app.tables import metadata
from scripts import validate_research

Row = dict[str, Any]

RULE_SCHEMA_VERSION = 1  # docs/eligibility-engine.md

# Tables other tables point to, each with the key that says "this is the same row as last time".
# Order matters: a table comes after the ones it points to.
PARENTS = {
    "organisations": ("id",),
    "sources": ("id",),
    "schemes": ("id",),
    "scheme_versions": ("scheme_id", "year"),
    "institutions": ("id",),
}
# Nothing points to these, so each load replaces them.
CHILDREN = (
    "source_checks",
    "scheme_institutions",
    "scheme_relationships",
    "application_windows",
    "amount_schedule",
    "eligibility_rules",
    "evidence",
)


@dataclass
class Research:
    """Rows for every table. A row that belongs to a version names it as `version`."""

    rows: dict[str, list[Row]] = field(
        default_factory=lambda: {name: [] for name in (*PARENTS, *CHILDREN)}
    )
    skipped: list[str] = field(default_factory=list)

    def add(self, table: str, **row: Any) -> None:
        self.rows[table].append(row)


# --- Reading: YAML to rows -----------------------------------------------------------------------


def with_reasons(**values: Any) -> Row:
    """Turn a marker such as `not_stated` into NULL, and keep it as the reason (ADR 0004)."""
    reasons = {name: value for name, value in values.items() if value in set(MissingReason)}
    return {
        **{name: None if name in reasons else value for name, value in values.items()},
        "missing_values": reasons,
    }


# How to name a fact that sits in a list or a rule tree. Anything else is named by its path.
FACT_NAMES: dict[str, Callable[[Row], str]] = {
    "condition": lambda node: f"rule.{node['id']}",
    "manual": lambda node: f"rule.{node['id']}",
    "windows": lambda window: f"window.{window['applies_to']}",
    "amounts": lambda amount: f"amount.{amount['component']}.{amount['effective_from']}",
    "relationships": lambda link: f"relationship.{link['related_scheme']}",
}


def quoted_facts(node: Row, key: str = "") -> Iterator[tuple[str, Row]]:
    """Every quote in a record, however deep, with a name. So no evidence can be left behind."""
    if "quote" in node:
        yield key, node
    for name, child in node.items():
        for item in child if isinstance(child, list) else [child]:
            if isinstance(item, dict):
                path = f"{key}.{name.removesuffix('_source')}".removeprefix(".")
                yield from quoted_facts(
                    item, FACT_NAMES[name](item) if name in FACT_NAMES else path
                )


def as_json(rule: Row) -> Row:
    """JSON has no date type, so a date in a rule becomes text such as "2026-09-01"."""
    return json.loads(json.dumps(rule, default=dt.date.isoformat))


def read_research(folder: Path) -> Research:
    """Expects files the validator has passed."""
    research = Research()
    for organisation in load_list(folder, "organisations"):
        research.add("organisations", **organisation)
    for source in load_list(folder, "sources"):
        read_source(research, source)
    for path in sorted((folder / "schemes").glob("*/scheme.yaml")):
        read_scheme(research, path)
    for institution in load_list(folder, "institutions"):
        read_institution(research, institution)
    skip_links_to_unrecorded_schemes(research)
    return research


def load_list(folder: Path, name: str) -> list[Row]:
    return validate_research.load(folder / f"{name}.yaml")[name]


def read_source(research: Research, source: Row) -> None:
    research.add(
        "sources",
        id=source["id"],
        organisation_id=source["organisation"],
        title=source["title"],
        url=source["url"],
        tier=source["tier"],
        jurisdiction=source["jurisdiction"],
        source_type=source["source_type"],
        **with_reasons(publication_date=source["publication_date"]),
    )
    for check in source["checks"]:
        content_hash = check["content_hash"]
        research.add(
            "source_checks",
            source_id=source["id"],
            checked_on=check["date"],
            checked_by=check["by"],
            via=check.get("via"),
            content_hash=None if content_hash in set(MissingReason) else content_hash,
            change=check.get("change"),
        )


def read_scheme(research: Research, path: Path) -> None:
    scheme = validate_research.load(path)
    same_name = ("id", "name", "description", "category", "benefit_type", "discretionary")
    research.add(
        "schemes",
        **{name: scheme[name] for name in same_name},
        organisation_id=scheme["organisation"],
        repayable=scheme.get("repayable"),
        jurisdiction=scheme["jurisdiction"],
        year_basis=scheme["year_basis"],
        official_url=scheme["official_url"],
    )
    for link in scheme.get("relationships", []):
        research.add(
            "scheme_relationships",
            scheme_id=scheme["id"],
            related_scheme_id=link["related_scheme"],
            relation_type=link["type"],
            note=link["plain_english"],
        )
    add_evidence(research, scheme, scheme["id"], version=None)
    for version_path in sorted(path.parent.glob("*.yaml")):
        if version_path != path:
            read_version(research, validate_research.load(version_path), scheme)


def read_version(research: Research, record: Row, scheme: Row) -> None:
    version = (scheme["id"], str(record[scheme["year_basis"]]))
    application = record["application"]
    verification = record.get("verification") or {}
    amounts = record["amounts"]
    row = with_reasons(
        valid_from=record["valid_from"],
        valid_to=record["valid_to"],
        application_method=application["method"],
        required_documents=application["required_documents"],
    )
    if isinstance(amounts, str):  # a marker: there are no amounts to list
        row["missing_values"]["amounts"] = amounts
        amounts = []
    optional_notes = ("closes_rule", "late_applications", "apply_early_note", "other_funding_note")
    decision = ("verified_on", "verified_by", "recorded_by", "owner_confirmation")
    research.add(
        "scheme_versions",
        scheme_id=version[0],
        year=version[1],
        **row,
        application_url=application["url"],
        **{name: application.get(name) for name in optional_notes},
        amounts_note=record.get("amounts_note"),
        verification_status=record["verification_status"],
        publication_status=record["publication_status"],
        **{name: verification.get(name) for name in decision},
        published_on=(record.get("publication") or {}).get("published_on"),
    )
    for window in application["windows"]:
        research.add(
            "application_windows",
            version=version,
            applies_to=window["applies_to"],
            **with_reasons(opens_on=window["opens"], closes_on=window["closes"]),
        )
    amount_columns = (
        *("component", "amount_type", "currency", "benefit_type", "paid_to", "frequency"),
        *("effective_from", "effective_to"),
    )
    for amount in amounts:
        research.add(
            "amount_schedule",
            version=version,
            **{name: amount[name] for name in amount_columns},
            amount=Decimal(str(amount["amount"])),  # through text, so 818.44 stays exactly 818.44
            calculation_note=amount.get("calculation_note"),
        )
    for rule in record["rules"]:
        parse_rule(rule["rule"])  # the engine's own check, so no rule it can't read is stored
        research.add(
            "eligibility_rules",
            version=version,
            claimant=rule["claimant"],
            rule_schema_version=RULE_SCHEMA_VERSION,
            rule_definition=as_json(rule["rule"]),
        )
    add_evidence(research, record, scheme["id"], version)


def add_evidence(
    research: Research, record: Row, scheme_id: str, version: tuple[str, str] | None
) -> None:
    for key, fact in quoted_facts(record):
        research.add(
            "evidence",
            version=version,
            scheme_id=scheme_id,
            source_id=fact["source"],
            fact_key=key,
            basis=fact.get("basis", "official"),
            locator=fact["locator"],
            quote=fact["quote"],
        )


def read_institution(research: Research, institution: Row) -> None:
    funded = institution["publicly_funded"]
    website = institution["checklist"]["official_website"]
    money = institution["checklist"]["student_finance_page"]
    research.add(
        "institutions",
        id=institution["id"],
        organisation_id=institution["organisation"],
        jurisdiction=institution["jurisdiction"],
        provider_type=institution["provider_type"],
        **with_reasons(  # each is a sourced answer, or a marker
            publicly_funded=funded["value"] if isinstance(funded, dict) else funded,
            official_website=website["url"] if isinstance(website, dict) else website,
            money_page=money["url"] if isinstance(money, dict) else money,
        ),
    )
    answers = {True: "yes", False: "no", "unknown": "unknown"}
    participation = institution["participation"]
    for entry in participation if isinstance(participation, list) else []:
        research.add(
            "scheme_institutions",
            scheme_id=entry["scheme"],
            institution_id=institution["id"],
            participates=answers[entry["participates"]],
            source_id=entry.get("source"),
            locator=entry.get("locator"),
            quote=entry.get("quote"),
        )


def skip_links_to_unrecorded_schemes(research: Research) -> None:
    """The inventory names schemes that have no record yet. A foreign key can't point at those."""
    recorded = {scheme["id"] for scheme in research.rows["schemes"]}
    links = {
        "scheme_relationships": ("scheme_id", "related_scheme_id"),
        "scheme_institutions": ("institution_id", "scheme_id"),
    }
    for table, (start, end) in links.items():
        rows = research.rows[table]
        research.rows[table] = [row for row in rows if row[end] in recorded]
        research.skipped += [
            f"{row[start]} -> {row[end]}: no scheme record yet"
            for row in rows
            if row[end] not in recorded
        ]


# --- Writing: rows to PostgreSQL -----------------------------------------------------------------


def load(connection: Connection, research: Research) -> None:
    """Make the database match. The caller owns the transaction."""
    for name in CHILDREN:
        connection.execute(metadata.tables[name].delete())
    for name, key in PARENTS.items():
        upsert(connection, metadata.tables[name], key, research.rows[name])
    for name, key in reversed(PARENTS.items()):
        delete_missing(connection, metadata.tables[name], key, research.rows[name])

    versions = metadata.tables["scheme_versions"]
    found = connection.execute(select(versions.c.scheme_id, versions.c.year, versions.c.id))
    version_ids = {(scheme_id, year): id_ for scheme_id, year, id_ in found}
    for name in CHILDREN:
        rows = [
            {("scheme_version_id" if k == "version" else k): v for k, v in row.items()}
            for row in research.rows[name]
        ]
        for row in rows:
            if row.get("scheme_version_id"):
                row["scheme_version_id"] = version_ids[row["scheme_version_id"]]
        if rows:
            connection.execute(insert(metadata.tables[name]), rows)


def upsert(connection: Connection, table: Table, key: tuple[str, ...], rows: list[Row]) -> None:
    """Insert each row, or update the one with the same key. Generated ids survive the update."""
    if not rows:
        return
    statement = insert(table)
    changes = {name: statement.excluded[name] for name in rows[0] if name not in key}
    connection.execute(statement.on_conflict_do_update(index_elements=key, set_=changes), rows)


def delete_missing(
    connection: Connection, table: Table, key: tuple[str, ...], rows: list[Row]
) -> None:
    kept = [tuple(row[name] for name in key) for row in rows]
    columns = tuple_(*(table.c[name] for name in key))
    connection.execute(table.delete().where(columns.not_in(kept)))


def main() -> int:
    if validate_research.main() != 0:
        print("Nothing was loaded.")
        return 1
    research = read_research(validate_research.RESEARCH)
    if not research.rows["scheme_versions"]:
        print("There are no scheme records, and loading none would empty the database. Stopped.")
        return 1
    try:
        with make_engine(load_settings()).begin() as connection:
            load(connection, research)
    except ConfigurationError as error:
        print(f"{error}. Nothing was loaded.")
        return 1
    except DBAPIError as error:
        print(f"PostgreSQL said: {str(error.orig).strip()}\nNothing was loaded.")
        print("Is the database running, and has `alembic upgrade head` been run?")
        return 1
    print("Loaded " + ", ".join(f"{len(rows)} {name}" for name, rows in research.rows.items()))
    for link in research.skipped:
        print(f"Skipped {link}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
