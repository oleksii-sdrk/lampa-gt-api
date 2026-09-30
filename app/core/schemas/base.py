from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints


class BaseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class IDMixin(BaseModel):
    id: UUID


class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime


type NonEmptyString = Annotated[str, StringConstraints(min_length=1)]

type NonBlankString = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1)
]
