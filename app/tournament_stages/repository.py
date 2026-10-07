from collections.abc import Mapping, Sequence
from typing import ClassVar
from uuid import UUID

from sqlalchemy import ColumnElement, delete, select

from app.core.db.errors import ConstraintMessage
from app.tournament_stages.model import START_TIME_UNIQUE, TournamentStage
from app.tournament_stages.schemas import (
    TournamentStageInsertDTO,
    TournamentStageUpdateDTO,
)
from app.tournament_stages.service import TournamentStageRepositoryABC


class TournamentStageRepository(TournamentStageRepositoryABC):
    entity_name = "Tournament stage"
    constraint_messages: ClassVar[Mapping[str, ConstraintMessage]] = {
        START_TIME_UNIQUE: ConstraintMessage(
            "stage_start_time_taken",
            "Another stage of this tournament starts at the same time",
        ),
    }

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[TournamentStage]:
        stmt = (
            select(TournamentStage)
            .where(*filters)
            .order_by(TournamentStage.starts_at, TournamentStage.id)
            .limit(limit)
            .offset(offset)
        )
        result = await self._db.execute(stmt)
        return result.scalars().all()

    async def create_many(
        self, *, payloads: Sequence[TournamentStageInsertDTO]
    ) -> Sequence[TournamentStage]:
        rows = [
            TournamentStage(**payload.model_dump()) for payload in payloads
        ]
        self._db.add_all(rows)
        await self._flush()
        return rows

    async def update_many(
        self,
        *,
        payloads: Mapping[UUID, TournamentStageUpdateDTO],
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[TournamentStage]:
        stmt = (
            select(TournamentStage)
            .where(TournamentStage.id.in_(payloads))
            .where(*filters)
            .execution_options(populate_existing=True)
        )
        result = await self._db.execute(stmt)
        order = {id: i for i, id in enumerate(payloads)}
        rows = sorted(result.scalars(), key=lambda row: order[row.id])

        # Stages may swap their start times, which is a duplicate in between.
        await self._defer(START_TIME_UNIQUE)

        for row in rows:
            for k, v in (
                payloads[row.id].model_dump(exclude_unset=True).items()
            ):
                setattr(row, k, v)

        await self._flush()
        await self._check_deferred(START_TIME_UNIQUE)
        return rows

    async def delete_many(
        self, *, ids: list[UUID], filters: Sequence[ColumnElement[bool]] = ()
    ) -> Sequence[TournamentStage]:
        stmt = (
            delete(TournamentStage)
            .where(TournamentStage.id.in_(ids))
            .where(*filters)
            .returning(TournamentStage)
        )
        rows = await self._guard(self._db.execute(stmt))
        return rows.scalars().all()
