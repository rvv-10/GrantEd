"""Judge one student against every scheme, then choose the group each result belongs in.

Grouping is here and not in the engine because it needs facts about the scheme, such as limited
funds, and about GrantEd, such as which questions it asks. The engine only knows the rule.
"""

from datetime import date

from sqlalchemy.orm import Session

from app.assessment.schemas import Assessment, Group, Reason, Result
from app.eligibility.evaluate import Evaluation, Explanation, Profile, evaluate
from app.eligibility.rules import Node, parse_rule
from app.eligibility.truth import Truth
from app.institutions.service import college_facts
from app.profile.fields import COLLEGE_FACTS
from app.schemes import repository as schemes
from app.schemes.models import Scheme, SchemeVersion
from app.schemes.service import link_to
from app.sources import repository as sources
from app.sources.models import Source

# The scheme, its year, the claimant, the rule and how it came out.
Judged = tuple[Scheme, SchemeVersion, str, Node, Evaluation]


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
    cited = {reason.source for *_, found in judged for reason in found.explanations}
    links = sources.get_sources(session, cited)
    results = [
        describe(scheme, version, claimant, found, links, college_known="college" in answers)
        for scheme, version, claimant, _, found in judged
    ]
    order = list(Group)
    # Within a group, a scheme that needs an exception comes last. Otherwise they stay by name.
    results.sort(key=lambda result: (order.index(result.group), result.needs_exception))
    return Assessment(as_of=as_of, results=results)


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
    links: dict[str, Source],
    *,
    college_known: bool,
) -> Result:
    questions = questions_to_ask(found.unanswered, college_known=college_known)
    return Result(
        scheme_id=scheme.id,
        name=scheme.name,
        year=version.year,
        claimant=claimant,
        group=choose_group(
            found.result, discretionary=scheme.discretionary, has_questions=bool(questions)
        ),
        discretionary=scheme.discretionary,
        needs_exception=found.needs_exception,
        questions=questions,
        checks=[
            write_reason(reason, links)
            for reason in found.explanations
            if is_for_the_student_to_check(reason, college_known=college_known)
        ],
        reasons=[write_reason(reason, links) for reason in found.explanations],
        official_url=scheme.official_url,
        application_url=version.application_url,
        verified_on=version.verified_on,
        published=version.publication_status == "published",
    )


def write_reason(reason: Explanation, links: dict[str, Source]) -> Reason:
    return Reason(
        id=reason.id,
        kind=reason.kind,
        result=reason.result.value,
        plain_english=reason.plain_english,
        basis=reason.basis,
        source=link_to(links[reason.source]),
        locator=reason.locator,
        quote=reason.quote,
    )
