"""The scheme catalogue: what a student can browse without answering anything."""

from collections.abc import Iterable
from datetime import date
from itertools import groupby

from sqlalchemy.orm import Session

from app.core import coverage
from app.core.memory import recall
from app.core.vocabulary import (
    Category,
    Jurisdiction,
    MissingReason,
    PublicationStatus,
    YearBasis,
)
from app.eligibility.evaluate import Explanation, Profile, evaluate
from app.eligibility.rules import (
    AllNode,
    AnyNode,
    ConditionNode,
    Manual,
    Node,
    NotNode,
    parse_rule,
)
from app.eligibility.rules import Requirement as RuleRequirement
from app.eligibility.truth import Truth
from app.institutions import repository as institutions
from app.institutions.service import college_facts
from app.profile.fields import FIELDS, TAX_YEAR
from app.schemes import repository
from app.schemes.models import (
    AmountSchedule,
    ApplicationWindow,
    Scheme,
    SchemeRelationship,
    SchemeVersion,
)
from app.schemes.schemas import (
    Amount,
    ListedScheme,
    MayFit,
    Note,
    Relationship,
    Requirement,
    Rule,
    RuleGroup,
    SchemeDetail,
    Version,
    Window,
    WindowStatus,
)
from app.sources import repository as sources
from app.sources.models import Evidence, Source
from app.sources.schemas import CheckedSource, Fact, SourceLink


def is_asked_about(scheme: Scheme, version: SchemeVersion) -> bool:
    """False for another tax year's record: answers about one year don't fit another's rules."""
    return scheme.year_basis != YearBasis.TAX_YEAR or version.year == TAX_YEAR


def _asked_about_first(scheme: Scheme, versions: Iterable[SchemeVersion]) -> list[SchemeVersion]:
    return sorted(versions, key=lambda version: not is_asked_about(scheme, version))


def list_schemes(
    session: Session,
    today: date,
    *,
    preview: bool,
    jurisdiction: Jurisdiction | None = None,
    category: Category | None = None,
) -> list[ListedScheme]:
    return [
        scheme
        for scheme in _all_schemes(session, today, preview=preview)
        if jurisdiction in (None, scheme.jurisdiction) and category in (None, scheme.category)
    ]


def _all_schemes(session: Session, today: date, *, preview: bool) -> list[ListedScheme]:
    return recall(
        session, ("list", preview, today), lambda: _find_schemes(session, today, preview=preview)
    )


def _find_schemes(session: Session, today: date, *, preview: bool) -> list[ListedScheme]:
    rows = repository.list_versions(session, include_verified=preview)
    providers = institutions.get_organisation_names(session)
    ids = [version.id for _, version in rows]
    windows = repository.list_windows(session, ids)
    amounts = repository.list_amounts(session, ids)
    rules = [
        (rule.scheme_version_id, parse_rule(rule.rule_definition))
        for rule in repository.list_rules_of(session, ids)
    ]
    # What each choice says about a student, once for the whole list.
    choices = {
        "college": {
            college: {"college": college, **college_facts(session, college)}
            for college in FIELDS["college"].choices
            if college not in coverage.COLLEGES_FOR_LATER
        },
        "study_level": {level: {"study_level": level} for level in FIELDS["study_level"].choices},
    }
    listed = []
    for scheme, group in groupby(rows, key=lambda row: row[0]):
        versions = _asked_about_first(scheme, (version for _, version in group))
        own = {version.id for version in versions}
        trees = [tree for version_id, tree in rules if version_id in own]
        listed.append(
            ListedScheme(
                **_summary(scheme, versions, providers),
                windows=[
                    describe_window(window, today)
                    for window in windows
                    if window.scheme_version_id in own
                ],
                may_fit=MayFit(
                    **{
                        field: [
                            choice
                            for choice, profile in profiles.items()
                            if any(is_possible(tree, profile, today) for tree in trees)
                        ]
                        for field, profiles in choices.items()
                    }
                ),
                amounts=[
                    describe_amount(amount) for amount in amounts if _belongs(amount, versions[0])
                ],
                amounts_note=versions[0].amounts_note,
            )
        )
    return listed


def is_possible(rule: Node, profile: Profile, today: date) -> bool:
    """False only if these answers alone rule it out. The engine judges, so there's no second copy
    of who a scheme is for."""
    found = evaluate(profile, rule, today)
    return found.result is not Truth.FALSE and not found.needs_exception


def get_scheme(
    session: Session, scheme_id: str, today: date, *, preview: bool
) -> SchemeDetail | None:
    """None if there's no such scheme, or none that may be shown. The caller can't tell which."""
    # Looked up in the list first, so a made-up id never reaches PostgreSQL or fills the memory.
    if scheme_id not in {scheme.id for scheme in _all_schemes(session, today, preview=preview)}:
        return None
    return recall(
        session,
        ("scheme", scheme_id, preview, today),
        lambda: _find_scheme(session, scheme_id, today, preview=preview),
    )


def _find_scheme(session: Session, scheme_id: str, today: date, *, preview: bool) -> SchemeDetail:
    rows = repository.list_versions(session, include_verified=preview, scheme_id=scheme_id)
    scheme = rows[0][0]
    versions = _asked_about_first(scheme, (version for _, version in rows))
    ids = [version.id for version in versions]

    evidence = sources.list_evidence(session, scheme_id, ids)
    cited = {item.source_id for item in evidence}  # the rules' sources are in here too
    links = sources.get_sources(session, cited)
    checked = sources.get_last_checks(session, cited)
    windows = repository.list_windows(session, ids)
    amounts = repository.list_amounts(session, ids)
    rules = repository.list_rules_of(session, ids)
    shown = repository.get_visible_names(session, include_verified=preview)
    return SchemeDetail(
        **_summary(scheme, versions, institutions.get_organisation_names(session)),
        year_basis=scheme.year_basis,
        official_url=scheme.official_url,
        relationships=[
            _relationship(link, evidence, links, shown)
            for link in repository.list_relationships(session, scheme_id)
        ],
        versions=[
            _version(
                version,
                [describe_window(window, today) for window in windows if _belongs(window, version)],
                [describe_amount(amount) for amount in amounts if _belongs(amount, version)],
                [
                    Rule(
                        claimant=rule.claimant,
                        rule=describe_rule(parse_rule(rule.rule_definition), links),
                    )
                    for rule in rules
                    if _belongs(rule, version)
                ],
                _facts(evidence, version, links),
            )
            for version in versions
        ],
        sources=[
            CheckedSource(**link_to(source).model_dump(), last_checked_on=checked.get(source.id))
            for source in sorted(links.values(), key=lambda source: source.title)
        ],
    )


def window_status(
    opens_on: date | None, closes_on: date | None, missing: dict[str, str], today: date
) -> WindowStatus:
    """Never says "open" unless the recorded dates show it. `closes_on` is the last day to apply."""
    no_start = missing.get("opens_on") == MissingReason.NOT_APPLICABLE
    no_end = missing.get("closes_on") == MissingReason.NOT_APPLICABLE
    if no_start and no_end:
        return WindowStatus.NO_DATES
    if closes_on is not None and closes_on < today:
        return WindowStatus.CLOSED
    if opens_on is not None and opens_on > today:
        return WindowStatus.NOT_OPEN_YET
    has_started = opens_on is not None or no_start
    has_not_ended = closes_on is not None or no_end
    return WindowStatus.OPEN if has_started and has_not_ended else WindowStatus.CHECK


def describe_rule(node: Node, links: dict[str, Source]) -> RuleGroup | Requirement:
    """The rule tree with the student's wording, and without the fields and operators."""
    match node:
        case AllNode():
            return RuleGroup(kind="all", items=[describe_rule(n, links) for n in node.all])
        case AnyNode():
            return RuleGroup(kind="any", items=[describe_rule(n, links) for n in node.any])
        case NotNode():
            return RuleGroup(kind="not", items=[describe_rule(node.child, links)])
        case ConditionNode():
            return _requirement(node.condition, links)
        case _:
            return _requirement(node.manual, links)


def link_to(source: Source) -> SourceLink:
    return SourceLink(id=source.id, title=source.title, url=source.url)


def describe_note(asked: RuleRequirement | Explanation, links: dict[str, Source]) -> Note | None:
    """A note without its own source is for whoever checks the record, so it isn't shown."""
    if asked.note is None or asked.note_source is None:
        return None
    found = asked.note_source
    return Note(
        text=asked.note,
        basis="official",
        source=link_to(links[found.source]),
        locator=found.locator,
        quote=found.quote,
    )


def _requirement(asked: RuleRequirement, links: dict[str, Source]) -> Requirement:
    return Requirement(
        id=asked.id,
        kind=asked.kind if isinstance(asked, Manual) else "condition",
        plain_english=asked.plain_english,
        note=describe_note(asked, links),
        basis=asked.basis,
        source=link_to(links[asked.source]),
        locator=asked.locator,
        quote=asked.quote,
    )


def _summary(scheme: Scheme, versions: list[SchemeVersion], providers: dict[str, str]) -> dict:
    same_name = (
        *("id", "name", "description", "jurisdiction", "category", "benefit_type"),
        *("discretionary", "repayable"),
    )
    return {
        **{name: getattr(scheme, name) for name in same_name},
        "provider": providers[scheme.organisation_id],
        "years": [version.year for version in versions],
        "published": all(_is_published(version) for version in versions),
    }


def _is_published(version: SchemeVersion) -> bool:
    return version.publication_status == PublicationStatus.PUBLISHED


def _belongs(row: object, version: SchemeVersion) -> bool:
    return row.scheme_version_id == version.id


def _relationship(
    link: SchemeRelationship,
    evidence: Iterable[Evidence],
    links: dict[str, Source],
    shown: dict[str, str],
) -> Relationship:
    fact_key = f"relationship.{link.related_scheme_id}"
    proof = next(item for item in evidence if item.fact_key == fact_key)
    return Relationship(
        relation_type=link.relation_type,
        note=link.note,
        related_scheme_id=link.related_scheme_id if link.related_scheme_id in shown else None,
        related_scheme_name=shown.get(link.related_scheme_id),
        basis=proof.basis,
        source=link_to(links[proof.source_id]),
        locator=proof.locator,
        quote=proof.quote,
    )


def describe_window(window: ApplicationWindow, today: date) -> Window:
    return Window(
        applies_to=window.applies_to,
        status=window_status(window.opens_on, window.closes_on, window.missing_values, today),
        opens_on=window.opens_on,
        closes_on=window.closes_on,
        missing=window.missing_values,
    )


def describe_amount(amount: AmountSchedule) -> Amount:
    return Amount.model_validate(amount, from_attributes=True)


def _facts(
    evidence: Iterable[Evidence], version: SchemeVersion, links: dict[str, Source]
) -> list[Fact]:
    return [
        Fact(
            fact=item.fact_key,
            basis=item.basis,
            source=link_to(links[item.source_id]),
            locator=item.locator,
            quote=item.quote,
        )
        for item in evidence
        if item.scheme_version_id in (None, version.id) and not _is_shown_elsewhere(item.fact_key)
    ]


def _is_shown_elsewhere(fact_key: str) -> bool:
    """A relationship and a rule carry their own quote. Part of a rule, such as
    `rule.income_under_limit.increase`, doesn't, so it stays with the facts."""
    kind, *rest = fact_key.split(".")
    return kind == "relationship" or (kind == "rule" and len(rest) == 1)


def _version(
    version: SchemeVersion,
    windows: list[Window],
    amounts: list[Amount],
    rules: list[Rule],
    facts: list[Fact],
) -> Version:
    same_name = (
        *("year", "valid_from", "valid_to", "application_method", "application_url"),
        *("required_documents", "closes_rule", "late_applications", "apply_early_note"),
        *("other_funding_note", "amounts_note", "verified_on"),
    )
    return Version(
        **{name: getattr(version, name) for name in same_name},
        windows=windows,
        amounts=amounts,
        missing=version.missing_values,
        rules=rules,
        facts=facts,
        published=_is_published(version),
    )
