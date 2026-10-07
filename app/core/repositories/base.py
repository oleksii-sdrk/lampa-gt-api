from abc import ABC, abstractmethod
from collections.abc import Awaitable, Mapping, Sequence
from typing import ClassVar
from uuid import UUID

from sqlalchemy import ColumnElement, text

from app.core.db.errors import ConstraintMessage, map_db_error
from app.core.db.session import DBSessionDep
from app.core.models.base import Base
from app.core.schemas.base import BaseDTO


class BaseRepository[ModelT](ABC):
    entity_name: str
    # Client-facing messages for the constraints a user can actually violate.
    constraint_messages: ClassVar[Mapping[str, ConstraintMessage]] = {}

    def __init__(self, db: DBSessionDep):
        self._db = db

    async def _guard[T](self, awaitable: Awaitable[T]) -> T:
        try:
            return await awaitable
        except Exception as err:
            mapped = map_db_error(
                err,
                entity_name=self.entity_name,
                messages=self.constraint_messages,
            )
            if mapped is err:
                raise
            raise mapped from err

    async def _flush(self) -> None:
        await self._guard(self._db.flush())

    @abstractmethod
    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[ModelT]: ...


class AbstractRepository[
    ModelT: Base,
    C: BaseDTO,
    U: BaseDTO,
](BaseRepository[ModelT]):
    @abstractmethod
    async def get_one(self, *, id: UUID) -> ModelT | None: ...

    @abstractmethod
    async def create_one(self, *, payload: C) -> ModelT: ...

    @abstractmethod
    async def update_one(self, *, id: UUID, payload: U) -> ModelT | None: ...

    @abstractmethod
    async def delete_one(self, *, id: UUID) -> ModelT | None: ...


class AbstractBulkRepository[
    ModelT: Base,
    C: BaseDTO,
    U: BaseDTO,
](BaseRepository[ModelT]):
    """A repository whose entities are created, updated and deleted in batches, all or nothing."""

    async def _defer(self, *constraints: str) -> None:
        """Postpones the checks of deferrable constraints to `_check_deferred`."""
        await self._db.execute(
            text(f"SET CONSTRAINTS {', '.join(constraints)} DEFERRED")
        )

    async def _check_deferred(self, *constraints: str) -> None:
        """Runs the postponed checks now, so a violation fails this request.

        Without it they would run at the commit, which the session dependency
        does only after the response has been sent.
        """
        await self._guard(
            self._db.execute(
                text(f"SET CONSTRAINTS {', '.join(constraints)} IMMEDIATE")
            )
        )

    @abstractmethod
    async def create_many(
        self, *, payloads: Sequence[C]
    ) -> Sequence[ModelT]: ...

    @abstractmethod
    async def update_many(
        self,
        *,
        payloads: Mapping[UUID, U],
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[ModelT]:
        """Applies all changes in one transaction; unknown ids are skipped."""

    @abstractmethod
    async def delete_many(
        self, *, ids: list[UUID], filters: Sequence[ColumnElement[bool]] = ()
    ) -> Sequence[ModelT]: ...
