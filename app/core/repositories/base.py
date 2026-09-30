from abc import ABC, abstractmethod
from typing import Generic, Sequence, TypeVar
from uuid import UUID

from sqlalchemy import ColumnElement

from app.core.db.session import DBSessionDep
from app.core.exceptions import map_db_error
from app.core.models.base import Base
from app.core.schemas.base import BaseDTO

ModelT = TypeVar("ModelT", bound=Base)
CreateDTOT = TypeVar("CreateDTOT", bound=BaseDTO)
UpdateDTOT = TypeVar("UpdateDTOT", bound=BaseDTO)


class AbstractRepository(ABC, Generic[ModelT, CreateDTOT, UpdateDTOT]):
    entity_name: str

    def __init__(self, db: DBSessionDep):
        self._db = db

    async def _flush(self) -> None:
        try:
            await self._db.flush()
        except Exception as err:
            mapped = map_db_error(err, entity_name=self.entity_name)
            if mapped is err:
                raise
            raise mapped from err

    @abstractmethod
    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[ModelT]: ...

    @abstractmethod
    async def get_one(self, *, id: UUID) -> ModelT | None: ...

    @abstractmethod
    async def create_one(self, *, payload: CreateDTOT) -> ModelT: ...

    @abstractmethod
    async def update_one(self, *, id: UUID, payload: UpdateDTOT) -> ModelT | None: ...

    @abstractmethod
    async def delete_one(self, *, id: UUID) -> ModelT | None: ...
