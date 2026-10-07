from collections.abc import Mapping, Sequence
from typing import ClassVar
from uuid import UUID

from sqlalchemy import ColumnElement, delete, exists, select

from app.core.db.errors import ConstraintMessage
from app.tournament_stage_sessions.model import (
    SESSION_ORDER_UNIQUE,
    TournamentStageSession,
)
from app.tournament_stage_sessions.schemas import (
    TournamentStageSessionInsertDTO,
    TournamentStageSessionUpdateDTO,
)
from app.tournament_stage_sessions.service import (
    TournamentStageSessionRepositoryABC,
)
from app.tournament_stages.model import TournamentStage


class TournamentStageSessionRepository(TournamentStageSessionRepositoryABC):
    entity_name = "Tournament stage session"
    constraint_messages: ClassVar[Mapping[str, ConstraintMessage]] = {
        SESSION_ORDER_UNIQUE: ConstraintMessage(
            "session_order_taken",
            "Another session of this stage has the same order",
        ),
    }

    async def stage_exists(
        self, *, stage_id: UUID, tournament_id: UUID
    ) -> bool:
        stmt = select(
            exists().where(
                TournamentStage.id == stage_id,
                TournamentStage.tournament_id == tournament_id,
            )
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[TournamentStageSession]:
        stmt = (
            select(TournamentStageSession)
            .where(*filters)
            .order_by(
                TournamentStageSession.stage_id,
                TournamentStageSession.session_order,
            )
            .limit(limit)
            .offset(offset)
        )
        result = await self._db.execute(stmt)
        return result.scalars().all()

    async def create_many(
        self, *, payloads: Sequence[TournamentStageSessionInsertDTO]
    ) -> Sequence[TournamentStageSession]:
        rows = [
            TournamentStageSession(**payload.model_dump())
            for payload in payloads
        ]
        self._db.add_all(rows)
        await self._flush()
        return rows

    async def update_many(
        self,
        *,
        payloads: Mapping[UUID, TournamentStageSessionUpdateDTO],
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[TournamentStageSession]:
        result = await self._db.execute(
            select(TournamentStageSession)
            .where(TournamentStageSession.id.in_(payloads))
            .where(*filters)
            .execution_options(populate_existing=True)
        )
        order = {id: i for i, id in enumerate(payloads)}
        rows = sorted(result.scalars(), key=lambda row: order[row.id])

        # Sessions may swap their order, which is a duplicate in between.
        await self._defer(SESSION_ORDER_UNIQUE)

        for row in rows:
            for k, v in (
                payloads[row.id].model_dump(exclude_unset=True).items()
            ):
                setattr(row, k, v)

        await self._flush()
        await self._check_deferred(SESSION_ORDER_UNIQUE)

        return rows

    async def delete_many(
        self, *, ids: list[UUID], filters: Sequence[ColumnElement[bool]] = ()
    ) -> Sequence[TournamentStageSession]:
        stmt = (
            delete(TournamentStageSession)
            .where(TournamentStageSession.id.in_(ids))
            .where(*filters)
            .returning(TournamentStageSession)
        )
        rows = await self._guard(self._db.execute(stmt))
        return rows.scalars().all()
