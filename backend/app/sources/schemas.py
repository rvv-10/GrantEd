"""How a source and a quoted fact look to the website."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class SourceLink(BaseModel):
    id: str
    title: str
    url: str


class Quoted(BaseModel):
    """The official words behind something GrantEd says."""

    basis: Literal["official", "interpretation"]
    source: SourceLink
    locator: str = Field(description="Where on the page to look")
    quote: str


class Fact(Quoted):
    fact: str = Field(description="What the quote supports, such as `application.method`")


class CheckedSource(SourceLink):
    last_checked_on: date | None = Field(description="When GrantEd last read the page")
