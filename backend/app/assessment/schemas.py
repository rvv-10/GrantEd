"""What an assessment looks like to the website."""

from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

from app.core.vocabulary import BenefitType, Category, Jurisdiction
from app.profile.schemas import MoneyBand
from app.schemes.schemas import Amount, Requirement, Window

NOTICE = (
    "This is guidance, not an official decision. Only the provider can decide. "
    "Check the linked official page before you apply."
)


class Group(StrEnum):
    """In the order a student sees them."""

    LIKELY = "likely_eligible"
    POTENTIAL = "potentially_eligible"
    MORE_INFORMATION = "more_information_needed"
    NOT_MATCHED = "not_matched"


class Reason(Requirement):
    """One requirement, how it came out, and the official words behind it."""

    result: Literal["TRUE", "FALSE", "UNKNOWN"]


class Line(BaseModel):
    """How one line of a scheme's rules came out for this student."""

    mark: Literal["yes", "no", "ask", "open"] = Field(
        description="`ask`: the provider settles it. `open`: an answer would"
    )
    lines: list["Line"]


class Result(BaseModel):
    """One scheme, in one year, for one kind of claimant."""

    scheme_id: str
    name: str
    description: str
    provider: str
    category: Category
    benefit_type: BenefitType
    jurisdiction: Jurisdiction
    year: str
    claimant: Literal["student", "parent"]
    group: Group
    discretionary: bool = Field(description="Places or funds are limited, so the provider decides")
    needs_exception: bool = Field(description="Only possible if one of the exceptions applies")
    near_limit: bool = Field(
        description="Only the income stands in the way, and the answer's lowest figure is the "
        "first one over the limit"
    )
    questions: list[str] = Field(description="Unanswered questions that could change the result")
    checks: list[Reason] = Field(description="What's left for the student to check elsewhere")
    met: list[Reason] = Field(description="Conditions that hold, and that the result rests on")
    unmet: list[Reason] = Field(
        description="Conditions behind a no, or behind needing an exception. If there were several "
        "ways in, the closest"
    )
    lines: list[Line] = Field(
        description="The rule from GET /schemes/{scheme_id}, line by line and in its order. If "
        "the whole rule is one requirement or one choice, it's a single line"
    )
    windows: list[Window]
    closes_rule: str | None
    late_applications: str | None
    amounts: list[Amount]
    amounts_note: str | None = Field(description="Why no amounts are listed")
    application_method: str | None
    required_documents: str | None
    official_url: str
    application_url: str
    verified_on: date
    published: bool = Field(description="False only in a preview")


class Choice(BaseModel):
    """One possible answer. Send `value` back exactly as it is."""

    value: bool | str | MoneyBand
    label: str


class Question(BaseModel):
    """A question that could still change a result. With no `choices`, the answer is a number."""

    name: str = Field(description="The key to send the answer under")
    topic: str
    question: str
    hint: str = Field(description="Help with answering, or empty")
    choices: list[Choice]
    lowest: int | None = Field(description="The smallest number allowed")
    highest: int | None = Field(description="The largest number allowed")
    sensitive: bool = Field(description="Some students would rather not say")
    needs_consent: bool = Field(description="About health, so the student has to agree to it first")


class StillPossible(BaseModel):
    """How many schemes of one category the answers so far haven't ruled out."""

    category: Category
    possible: int
    total: int


class NextQuestions(BaseModel):
    questions: list[Question] = Field(
        description="The questions still worth asking, in order. An answered one is only here if a "
        "closer figure would help"
    )
    unneeded: list[str] = Field(
        description="Answers that no longer apply, because of an earlier one. Leave them out"
    )
    still_possible: list[StillPossible] = Field(
        description="Counts only, so a page can show the choice narrowing. The results say which"
    )


class MoneyPage(BaseModel):
    college: str
    url: str


class Assessment(BaseModel):
    notice: str = NOTICE
    as_of: date
    money_page: MoneyPage | None = Field(description="Where their college helps with money")
    elsewhere: int = Field(
        description="How many schemes were left out because their college alone rules them out"
    )
    results: list[Result]
