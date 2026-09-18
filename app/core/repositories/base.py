from abc import ABC, abstractmethod
from typing import Generic, Sequence, TypeVar
from uuid import UUID

from app.core.models.base import Base
from app.core.schemas.base import BaseDTO

ModelT = TypeVar("ModelT", bound=Base)
CreateDTOT = TypeVar("CreateDTOT", bound=BaseDTO)
UpdateDTOT = TypeVar("UpdateDTOT", bound=BaseDTO)


class AbstractRepository(ABC, Generic[ModelT, CreateDTOT, UpdateDTOT]):
    @abstractmethod
    async def get_many(self, *, limit: int, offset: int) -> Sequence[ModelT]: ...

    @abstractmethod
    async def get_one(self, *, id: UUID) -> ModelT | None: ...

    @abstractmethod
    async def create_one(self, *, payload: CreateDTOT) -> UUID: ...

    @abstractmethod
    async def update_one(self, *, id: UUID, payload: UpdateDTOT) -> UUID | None: ...

    @abstractmethod
    async def delete_one(self, *, id: UUID) -> UUID | None: ...
