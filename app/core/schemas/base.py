from datetime import datetime
from typing import Annotated, TypeVar
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints


def _unique[T](items: list[T]) -> list[T]:
    if len(set(items)) != len(items):
        raise ValueError("Items must not repeat")
    return items


T = TypeVar("T")
UniqueList = Annotated[list[T], AfterValidator(_unique)]


class BaseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class IDMixin(BaseModel):
    id: UUID


class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime


class BaseDeleteDTO(BaseModel):
    ids: UniqueList[UUID] = Field(min_length=1)


type NonEmptyString = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1)
]
