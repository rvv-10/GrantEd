"""What a rule may look like. Anything else is rejected before the engine sees it.

A rule is a tree of five kinds of node. Each is an object with exactly one key, which says its kind:
`all`, `any`, `not`, `condition` or `manual`. See docs/eligibility-engine.md.
"""

from typing import Annotated, Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Discriminator,
    Field,
    StringConstraints,
    Tag,
    TypeAdapter,
    model_validator,
)

Text = Annotated[str, StringConstraints(min_length=1)]
Scalar = bool | int | Text

ORDER = ("less_than", "less_than_or_equal", "greater_than", "greater_than_or_equal")


class Strict(BaseModel):
    """No unknown keys, no conversions ("5" isn't 5), and no changes once built."""

    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class Quote(Strict):
    """Where a fact comes from."""

    source: Text
    locator: Text
    quote: Text


class Increase(Quote):
    """An amount added to a money limit for each unit of a whole-number answer (ADR 0009)."""

    amount: int = Field(gt=0)
    for_each: Text


class Requirement(Quote):
    """What a condition and a manual check have in common."""

    id: Text
    plain_english: Text
    basis: Literal["official", "interpretation"]
    note: Text | None = None  # shown to students only if it has its own source
    note_source: Quote | None = None


class Condition(Requirement):
    """One question the student can answer."""

    field: Text
    operator: Literal[
        "equals",
        "not_equals",
        "in",
        "not_in",
        "less_than",
        "less_than_or_equal",
        "greater_than",
        "greater_than_or_equal",
    ]
    value: Scalar | Annotated[list[Scalar], Field(min_length=1)]
    increase: Increase | None = None

    @model_validator(mode="after")
    def value_suits_the_operator(self) -> "Condition":
        if (self.operator in ("in", "not_in")) != isinstance(self.value, list):
            takes_list = self.operator in ("in", "not_in")
            raise ValueError(f"{self.operator} needs a {'list' if takes_list else 'single value'}")
        if self.operator in ORDER and type(self.value) is not int:
            raise ValueError(f"{self.operator} needs a whole number")
        if self.increase and self.operator not in ("less_than", "less_than_or_equal"):
            raise ValueError("an increase only works on an upper limit")
        return self


class Manual(Requirement):
    """Something GrantEd can't check by asking the student, so it's always UNKNOWN (ADR 0008)."""

    kind: Literal["check", "exception"]


class AllNode(Strict):
    all: list["Node"] = Field(min_length=2)


class AnyNode(Strict):
    any: list["Node"] = Field(min_length=2)


class NotNode(Strict):
    child: "Node" = Field(alias="not")  # `not` is a Python keyword, so it can't be the name


class ConditionNode(Strict):
    condition: Condition


class ManualNode(Strict):
    manual: Manual


def only_key(node: Any) -> str | None:
    """Pick the model by the node's one key, so an error is about that kind and not all five."""
    return next(iter(node)) if isinstance(node, dict) and len(node) == 1 else None


Node = Annotated[
    Annotated[AllNode, Tag("all")]
    | Annotated[AnyNode, Tag("any")]
    | Annotated[NotNode, Tag("not")]
    | Annotated[ConditionNode, Tag("condition")]
    | Annotated[ManualNode, Tag("manual")],
    Discriminator(
        only_key,
        custom_error_type="rule_node",
        custom_error_message="must have exactly one key: all, any, not, condition or manual",
    ),
]

_RULE: TypeAdapter[Node] = TypeAdapter(Node)


def parse_rule(data: Any) -> Node:
    """Check a rule tree from YAML or JSONB. Raises pydantic.ValidationError if it's broken."""
    return _RULE.validate_python(data)
