from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, ValidationError
from pydantic_core import InitErrorDetails, PydanticCustomError


@dataclass(frozen=True)
class FieldRule:
    """A condition on a whole model that a client should see on one field.

    A field validator can only blame its own field and a model validator no
    field at all. A rule names the field it is about, so its error carries that
    field as `loc` for a form to show it there, and a stable `code` to
    translate by.
    """

    field_name: str
    code: str
    message: str
    is_violated: Callable[[Any], bool]
    ctx: Mapping[str, object] = field(default_factory=dict)


def requires(field_name: str, *, when_set: str) -> FieldRule:
    """`field_name` needs a value whenever `when_set` has one."""
    return FieldRule(
        field_name,
        "required_by_other_field",
        "{field} is required when {other_field} is set",
        lambda model: (
            getattr(model, field_name) is None
            and getattr(model, when_set) is not None
        ),
        {"field": field_name, "other_field": when_set},
    )


def check_rules[M: BaseModel](model: M, rules: Iterable[FieldRule]) -> M:
    """Raises one error per broken rule, all at once, each on its own field."""
    errors = [
        InitErrorDetails(
            type=PydanticCustomError(
                rule.code, rule.message, dict(rule.ctx) or None
            ),
            loc=(rule.field_name,),
            input=None,
        )
        for rule in rules
        if rule.is_violated(model)
    ]

    if errors:
        raise ValidationError.from_exception_data(type(model).__name__, errors)

    return model
