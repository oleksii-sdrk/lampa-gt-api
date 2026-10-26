from datetime import datetime
from typing import Annotated, ClassVar, TypeVar
from uuid import UUID

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationInfo,
    field_validator,
)


def _unique[T](items: list[T]) -> list[T]:
    if len(set(items)) != len(items):
        raise ValueError("Items must not repeat")
    return items


T = TypeVar("T")
UniqueList = Annotated[list[T], AfterValidator(_unique)]


class BaseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class BasePatchDTO(BaseDTO):
    """A partial update: a field that is sent may be null only if its column is."""

    nullable_fields: ClassVar[frozenset[str]] = frozenset()

    # Runs only for values that were sent, so an omitted field is never checked,
    # and the error points at the field (`loc`), which a form can highlight.
    @field_validator("*", mode="after")
    @classmethod
    def _reject_nulls(cls, value: object, info: ValidationInfo) -> object:
        if value is None and info.field_name not in cls.nullable_fields:
            raise ValueError("cannot be null")

        return value


class IDMixin(BaseModel):
    id: UUID


class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime


class ArchivableMixin(BaseModel):
    is_archived: bool


class BaseIdsDTO(BaseModel):
    ids: UniqueList[UUID] = Field(min_length=1)


class BaseDeleteDTO(BaseIdsDTO):
    pass


type NonEmptyString = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1)
]


class PaginationQuery(BaseModel):
    """Growing data (tournaments, user profiles): a page is always bounded."""

    limit: int = Field(default=20, ge=1, le=50)
    offset: int = Field(default=0, ge=0)


class CatalogQuery(BaseModel):
    """Game catalogs (cars, manufacturers, tracks...): no limit means all."""

    limit: int | None = Field(default=None, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class FilterQuery(BaseModel):
    include_archived: bool = False
