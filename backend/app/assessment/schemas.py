"""What an assessment looks like to the website."""

from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

from app.profile.schemas import MoneyBand
from app.schemes.schemas import Requirement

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


class Result(BaseModel):
    """One scheme, in one year, for one kind of claimant."""

    scheme_id: str
    name: str
    year: str
    claimant: Literal["student", "parent"]
    group: Group
    discretionary: bool = Field(description="Places or funds are limited, so the provider decides")
    needs_exception: bool = Field(description="Only possible if one of the exceptions applies")
    questions: list[str] = Field(description="Unanswered questions that could change the result")
    checks: list[Reason] = Field(description="What's left for the student to check elsewhere")
    reasons: list[Reason] = Field(description="Every requirement, met or not")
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


class NextQuestions(BaseModel):
    questions: list[Question] = Field(
        description="The questions still worth asking, in order. An answered one is only here if a "
        "closer figure would help"
    )
    unneeded: list[str] = Field(
        description="Answers that no longer apply, because of an earlier one. Leave them out"
    )


class Assessment(BaseModel):
    notice: str = NOTICE
    as_of: date
    results: list[Result]
