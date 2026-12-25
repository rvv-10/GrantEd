"""The answers in a request, checked against the field registry."""

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, create_model, model_validator

from app.eligibility.operators import Answer, Money
from app.profile.fields import FIELDS, ProfileField


class MoneyBand(BaseModel):
    """Whole euro or pounds: at least `low` and less than `high`. An exact 100 is 100 to 101."""

    model_config = ConfigDict(extra="forbid", strict=True)

    low: int = Field(ge=0)
    high: int | None = Field(description="null means there's no upper end")

    @model_validator(mode="after")
    def must_be_a_real_band(self) -> "MoneyBand":
        self.as_money()
        return self

    def as_money(self) -> Money:
        return Money(self.low, self.high)


class AnswersBase(BaseModel):
    """Every question is optional. Leave one out if it's skipped or the student isn't sure."""

    # strict: "true" isn't true, and 1 isn't either. forbid: a misspelt question is an error.
    model_config = ConfigDict(extra="forbid", strict=True)

    def as_profile(self) -> dict[str, Answer]:
        """Only what was answered. A skipped question is absent, which the engine calls UNKNOWN."""
        given = {name: getattr(self, name) for name in self.model_fields_set}
        return {
            name: answer.as_money() if isinstance(answer, MoneyBand) else answer
            for name, answer in given.items()
        }


def _type_of(field: ProfileField) -> Any:
    match field.kind:
        case "enum":
            return Literal[field.choices]
        case "boolean":
            return bool
        case "integer":
            return Annotated[int, Field(ge=field.lowest, le=field.highest)]
        case "money":
            return MoneyBand


def _optional(question: str) -> Any:
    """May be left out, but null is refused: "no answer" is written one way only."""
    return Field(
        default=None,
        description=question,
        json_schema_extra=lambda schema: schema.pop("default", None),
    )


# Built from the registry, so a new question is added in one place. College facts aren't accepted:
# GrantEd looks those up, and shouldn't be told them.
Answers = create_model(
    "Answers",
    __base__=AnswersBase,
    **{
        field.name: (_type_of(field), _optional(field.question))
        for field in FIELDS.values()
        if field.question is not None
    },
)
