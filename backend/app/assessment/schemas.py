"""What an assessment looks like to the website."""

from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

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


class Assessment(BaseModel):
    notice: str = NOTICE
    as_of: date
    results: list[Result]
