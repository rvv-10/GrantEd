"""Judge one student against every scheme, then choose the group each result belongs in.

Grouping is here and not in the engine because it needs facts about the scheme, such as limited
funds, and about GrantEd, such as which questions it asks. The engine only knows the rule.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from sqlalchemy.orm import Session

from app.assessment.schemas import Assessment, Group, Reason, Result
from app.eligibility.evaluate import Evaluation, Explanation, Profile, evaluate
from app.eligibility.rules import Node, parse_rule
from app.eligibility.truth import Truth
from app.institutions import repository as institutions
from app.institutions.service import college_facts
from app.profile.fields import COLLEGE_FACTS
from app.schemes import repository as schemes
from app.schemes.models import Scheme, SchemeVersion
from app.schemes.schemas import Amount, Window, WindowStatus
from app.schemes.service import describe_amount, describe_note, describe_window, link_to
from app.sources import repository as sources
from app.sources.models import Source

# The scheme, its year, the claimant, the rule and how it came out.
Judged = tuple[Scheme, SchemeVersion, str, Node, Evaluation]


@dataclass(frozen=True)
class Known:
    """What the results need besides the rules. Read in one go, the same for every student."""

    links: dict[str, Source]
    providers: dict[str, str]
    windows: list[tuple[int, Window]]  # each with the id of its version
    amounts: list[tuple[int, Amount]]
    college: bool  # did the student say which college?


def judge(
    session: Session, answers: Profile, as_of: date, *, preview: bool
) -> tuple[Profile, list[Judged]]:
    """Every visible rule, judged. Also the answers with what GrantEd knows about the college."""
    profile = {**answers, **college_facts(session, answers.get("college"))}
    judged = []
    for scheme, version, rule in schemes.list_rules(session, include_verified=preview):
        tree = parse_rule(rule.rule_definition)
        judged.append((scheme, version, rule.claimant, tree, evaluate(profile, tree, as_of)))
    return profile, judged


def assess(session: Session, answers: Profile, as_of: date, *, preview: bool) -> Assessment:
    """Reads the database but never writes to it, and logs nothing."""
    _, judged = judge(session, answers, as_of, preview=preview)
    versions = {version.id for _, version, *_ in judged}
    known = Known(
        links=sources.get_sources(
            session,
            {
                quoted.source
                for *_, found in judged
                for reason in found.explanations
                for quoted in (reason, reason.note_source)
                if quoted
            },
        ),
        providers=institutions.get_organisation_names(session),
        windows=[
            (window.scheme_version_id, describe_window(window, as_of))
            for window in schemes.list_windows(session, versions)
        ],
        amounts=[
            (amount.scheme_version_id, describe_amount(amount))
            for amount in schemes.list_amounts(session, versions)
        ],
        college="college" in answers,
    )
    results = [
        describe(scheme, version, claimant, found, known)
        for scheme, version, claimant, _, found in judged
    ]
    results.sort(key=usefulness)
    return Assessment(as_of=as_of, results=results)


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
    found: Evaluation,
    known: Known,
) -> Result:
    questions = questions_to_ask(found.unanswered, college_known=known.college)
    return Result(
        scheme_id=scheme.id,
        name=scheme.name,
        description=scheme.description,
        provider=known.providers[scheme.organisation_id],
        category=scheme.category,
        jurisdiction=scheme.jurisdiction,
        year=version.year,
        claimant=claimant,
        group=choose_group(
            found.result, discretionary=scheme.discretionary, has_questions=bool(questions)
        ),
        discretionary=scheme.discretionary,
        needs_exception=found.needs_exception,
        questions=questions,
        checks=write_reasons(
            (
                reason
                for reason in found.explanations
                if is_for_the_student_to_check(reason, college_known=known.college)
            ),
            known.links,
        ),
        met=write_reasons(found.met, known.links),
        unmet=write_reasons(found.unmet, known.links),
        windows=[window for version_id, window in known.windows if version_id == version.id],
        closes_rule=version.closes_rule,
        late_applications=version.late_applications,
        amounts=[amount for version_id, amount in known.amounts if version_id == version.id],
        amounts_note=version.amounts_note,
        application_method=version.application_method,
        required_documents=version.required_documents,
        official_url=scheme.official_url,
        application_url=version.application_url,
        verified_on=version.verified_on,
        published=version.publication_status == "published",
    )


def write_reasons(reasons: Iterable[Explanation], links: dict[str, Source]) -> list[Reason]:
    """Two ways into a scheme can ask for the same thing. A student only needs to read it once."""
    once: dict[str, Explanation] = {}
    for reason in reasons:
        once.setdefault(reason.plain_english, reason)
    return [write_reason(reason, links) for reason in once.values()]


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
