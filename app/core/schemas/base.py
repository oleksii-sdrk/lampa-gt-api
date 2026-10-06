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


class ArchivableMixin(BaseModel):
    is_archived: bool


class BaseDeleteDTO(BaseModel):
    ids: UniqueList[UUID] = Field(min_length=1)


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
