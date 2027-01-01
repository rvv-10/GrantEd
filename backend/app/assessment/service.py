"""Judge one student against every scheme, then choose the group each result belongs in.

Grouping is here and not in the engine because it needs facts about the scheme, such as limited
funds, and about GrantEd, such as which questions it asks. The engine only knows the rule.
"""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from sqlalchemy.orm import Session

from app.assessment.schemas import Assessment, Group, Line, MoneyPage, Reason, Result
from app.core.memory import recall
from app.eligibility.evaluate import (
    Evaluation,
    Explanation,
    Outcome,
    Profile,
    evaluate,
    fields_used,
)
from app.eligibility.operators import Money
from app.eligibility.rules import AllNode, Node, parse_rule
from app.eligibility.truth import Truth
from app.institutions import repository as institutions
from app.institutions.service import college_facts, money_page
from app.profile.fields import COLLEGE_FACTS
from app.schemes import repository as schemes
from app.schemes.models import Scheme, SchemeVersion
from app.schemes.schemas import Amount, Window, WindowStatus
from app.schemes.service import (
    describe_amount,
    describe_note,
    describe_window,
    is_asked_about,
    link_to,
)
from app.sources import repository as sources
from app.sources.models import Source

# The scheme, its year, the claimant and the rule.
Rule = tuple[Scheme, SchemeVersion, str, Node]
# The same, and how it came out.
Judged = tuple[Scheme, SchemeVersion, str, Node, Evaluation]


@dataclass(frozen=True)
class Known:
    """What the results need besides the rules. The same for every student, so it's kept."""

    links: dict[str, Source]
    providers: dict[str, str]
    windows: dict[int, list[Window]]  # by the id of the version
    amounts: dict[int, list[Amount]]


def read_rules(session: Session, *, preview: bool) -> list[Rule]:
    """Every visible rule that the questions are about, checked and ready to judge."""
    return recall(
        session,
        ("rules", preview),
        lambda: [
            (scheme, version, rule.claimant, parse_rule(rule.rule_definition))
            for scheme, version, rule in schemes.list_rules(session, include_verified=preview)
            if is_asked_about(scheme, version)
        ],
    )


def read_known(session: Session, as_of: date, *, preview: bool) -> Known:
    return recall(
        session,
        ("known", preview, as_of),
        lambda: _find_known(session, as_of, read_rules(session, preview=preview)),
    )


def _find_known(session: Session, as_of: date, rules: list[Rule]) -> Known:
    versions = {version.id for _, version, *_ in rules}
    windows, amounts = defaultdict(list), defaultdict(list)
    for window in schemes.list_windows(session, versions):
        windows[window.scheme_version_id].append(describe_window(window, as_of))
    for amount in schemes.list_amounts(session, versions):
        amounts[amount.scheme_version_id].append(describe_amount(amount))
    quoted = (
        found
        for *_, tree in rules
        for reason in evaluate({}, tree, as_of).explanations
        for found in (reason, reason.note_source)
        if found
    )
    return Known(
        links=sources.get_sources(session, {found.source for found in quoted}),
        providers=institutions.get_organisation_names(session),
        windows=dict(windows),
        amounts=dict(amounts),
    )


def judge(
    session: Session, answers: Profile, as_of: date, *, preview: bool
) -> tuple[Profile, list[Judged]]:
    """Every visible rule, judged. Also the answers with what GrantEd knows about the college."""
    profile = {**answers, **college_facts(session, answers.get("college"))}
    judged = [
        (scheme, version, claimant, tree, evaluate(profile, tree, as_of))
        for scheme, version, claimant, tree in read_rules(session, preview=preview)
    ]
    return profile, judged


def assess(session: Session, answers: Profile, as_of: date, *, preview: bool) -> Assessment:
    """Reads the database but never writes to it, and logs nothing."""
    profile, everything = judge(session, answers, as_of, preview=preview)
    college = {"college": answers["college"]} if "college" in answers else {}
    college |= college_facts(session, answers.get("college"))
    judged = [
        (scheme, version, claimant, tree, found)
        for scheme, version, claimant, tree, found in everything
        # An award at another college would bury the reasons that are worth reading.
        if found.result is not Truth.FALSE
        or evaluate(college, tree, as_of).result is not Truth.FALSE
    ]
    known = read_known(session, as_of, preview=preview)
    results = [
        describe(
            scheme,
            version,
            claimant,
            tree,
            found,
            known,
            near_limit=is_just_over(profile, tree, found, as_of),
            college_known="college" in answers,
        )
        for scheme, version, claimant, tree, found in judged
    ]
    results.sort(key=usefulness)
    shown = {scheme.id for scheme, *_ in judged}
    page = money_page(session, answers.get("college"))
    return Assessment(
        as_of=as_of,
        money_page=MoneyPage(college=page[0], url=page[1]) if page else None,
        elsewhere=len({scheme.id for scheme, *_ in everything} - shown),
        results=results,
    )


def is_ruled_out(found: Evaluation) -> bool:
    return found.result is Truth.FALSE or found.needs_exception


def is_just_over(profile: Profile, rule: Node, found: Evaluation, as_of: date) -> bool:
    """Would a euro less have made the difference?

    An income is a band, and no band straddles a limit (ADR 0009). So this is true for the first
    band over the limit, if everything else fits. What counts as income is the provider's to work
    out, so a no this close is worth asking about.
    """
    if not is_ruled_out(found):
        return False
    for name in ("household_income_eur", "household_income_gbp"):
        income = profile.get(name)
        if isinstance(income, Money) and income.low > 0 and name in fields_used(rule):
            less = {**profile, name: Money(income.low - 1, income.low)}
            if not is_ruled_out(evaluate(less, rule, as_of)):
                return True
    return False


def usefulness(result: Result) -> tuple[int, bool, bool]:
    """The order to show results in: by group, with the harder ones last. Ties stay by name."""
    is_closed = bool(result.windows) and all(
        window.status is WindowStatus.CLOSED for window in result.windows
    )
    return list(Group).index(result.group), result.needs_exception, is_closed


def choose_group(result: Truth, *, discretionary: bool, has_questions: bool) -> Group:
    """The table in docs/eligibility-engine.md, "What the student sees"."""
    if result is Truth.FALSE:
        return Group.NOT_MATCHED
    if result is Truth.TRUE:
        return Group.POTENTIAL if discretionary else Group.LIKELY
    return Group.MORE_INFORMATION if has_questions else Group.POTENTIAL


def questions_to_ask(unanswered: tuple[str, ...], *, college_known: bool) -> list[str]:
    """A fact about the college is never asked for. The question that leads to it is."""
    asked = ["college" if name in COLLEGE_FACTS else name for name in unanswered]
    return [name for name in dict.fromkeys(asked) if not (name == "college" and college_known)]


def is_for_the_student_to_check(reason: Explanation, *, college_known: bool) -> bool:
    """A provider's check, or a fact GrantEd doesn't hold about the college they chose."""
    if not reason.could_matter:
        return False
    about_college = bool(COLLEGE_FACTS.intersection(reason.missing))
    return reason.kind != "condition" or (about_college and college_known)


def describe(
    scheme: Scheme,
    version: SchemeVersion,
    claimant: str,
    tree: Node,
    found: Evaluation,
    known: Known,
    *,
    near_limit: bool,
    college_known: bool,
) -> Result:
    questions = questions_to_ask(found.unanswered, college_known=college_known)
    return Result(
        scheme_id=scheme.id,
        name=scheme.name,
        description=scheme.description,
        provider=known.providers[scheme.organisation_id],
        category=scheme.category,
        benefit_type=scheme.benefit_type,
        jurisdiction=scheme.jurisdiction,
        year=version.year,
        claimant=claimant,
        group=choose_group(
            found.result, discretionary=scheme.discretionary, has_questions=bool(questions)
        ),
        discretionary=scheme.discretionary,
        needs_exception=found.needs_exception,
        near_limit=near_limit,
        questions=questions,
        checks=write_reasons(
            (
                reason
                for reason in found.explanations
                if is_for_the_student_to_check(reason, college_known=college_known)
            ),
            known.links,
        ),
        met=write_reasons(found.met, known.links),
        unmet=write_reasons(found.unmet, known.links),
        lines=write_lines(tree, found.outcome, college_known=college_known),
        windows=known.windows.get(version.id, []),
        closes_rule=version.closes_rule,
        late_applications=version.late_applications,
        amounts=known.amounts.get(version.id, []),
        amounts_note=version.amounts_note,
        application_method=version.application_method,
        required_documents=version.required_documents,
        official_url=scheme.official_url,
        application_url=version.application_url,
        verified_on=version.verified_on,
        published=version.publication_status == "published",
    )


def write_lines(tree: Node, outcome: Outcome, *, college_known: bool) -> list[Line]:
    """One for each thing that has to be true, as the scheme's page lists them."""

    def write(node: Outcome) -> Line:
        if node.result is Truth.UNKNOWN:
            asks = questions_to_ask(node.missing, college_known=college_known)
            mark = "open" if asks else "ask"
        else:
            mark = "yes" if node.result is Truth.TRUE else "no"
        return Line(mark=mark, lines=[write(item) for item in node.items])

    return [write(item) for item in (outcome.items if isinstance(tree, AllNode) else [outcome])]


def write_reasons(reasons: Iterable[Explanation], links: dict[str, Source]) -> list[Reason]:
    """Two ways into a scheme can ask for the same thing. A student only needs to read it once."""
    once: dict[str, Explanation] = {}
    for reason in reasons:
        once.setdefault(reason.plain_english, reason)
    written = [write_reason(reason, links) for reason in once.values()]
    notes = set()
    for reason in written:  # the same goes for a note, such as what SUSI counts as income
        if reason.note and reason.note.text in notes:
            reason.note = None
        elif reason.note:
            notes.add(reason.note.text)
    return written


def write_reason(reason: Explanation, links: dict[str, Source]) -> Reason:
    return Reason(
        id=reason.id,
        kind=reason.kind,
        result=reason.result.value,
        plain_english=reason.plain_english,
        note=describe_note(reason, links),
        basis=reason.basis,
        source=link_to(links[reason.source]),
        locator=reason.locator,
        quote=reason.quote,
    )
