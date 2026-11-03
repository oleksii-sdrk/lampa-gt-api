from collections.abc import Sequence
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy.orm.attributes import set_committed_value

from app.tournament_stage_sessions.model import TournamentStageSession
from app.tournament_stages.model import TournamentStage
from app.tournaments.model import Tournament
from app.tournaments.schemas import TournamentInsertDTO, TournamentUpdateDTO
from app.tournaments.service import TournamentRepositoryABC
from app.track_layouts.model import TrackLayout


def _banned_cars_option():
    return selectinload(Tournament.banned_cars)


def _stages_option():
    return selectinload(Tournament.stages).options(
        selectinload(TournamentStage.sessions).options(
            joinedload(TournamentStageSession.track_layout).joinedload(
                TrackLayout.track
            ),
            joinedload(TournamentStageSession.required_car),
        ),
        selectinload(TournamentStage.confirmed_participants),
    )


def _participants_option():
    return selectinload(Tournament.participants)


class TournamentRepository(TournamentRepositoryABC):
    entity_name = "Tournament"

    async def _load_banned_cars(self, row: Tournament) -> None:
        """Loads `banned_cars` onto an already loaded row, skipping the query if empty."""
        if row.banned_car_ids:
            await self._db.refresh(row, attribute_names=["banned_cars"])
        else:
            set_committed_value(row, "banned_cars", [])

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[Tournament]:
        stmt = (
            select(Tournament)
            .options(
                _banned_cars_option(),
                _stages_option(),
                _participants_option(),
            )
            .where(*filters)
            .order_by(Tournament.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._db.execute(stmt)
        return result.scalars().all()

    async def get_one(self, *, id: UUID) -> Tournament | None:
        stmt = (
            select(Tournament)
            .where(Tournament.id == id)
            .execution_options(populate_existing=True)
        )

        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_one_detailed(self, *, id: UUID) -> Tournament | None:
        stmt = (
            select(Tournament)
            .options(
                _banned_cars_option(),
                _stages_option(),
                _participants_option(),
            )
            .where(Tournament.id == id)
            .execution_options(populate_existing=True)
        )

        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_one_with_stages(self, *, id: UUID) -> Tournament | None:
        stmt = (
            select(Tournament)
            .options(selectinload(Tournament.stages))
            .where(Tournament.id == id)
            .execution_options(populate_existing=True)
        )

        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def has_race(self, *, id: UUID) -> bool:
        stmt = select(
            select(TournamentStageSession.id)
            .join(TournamentStage)
            .where(
                TournamentStage.tournament_id == id,
                TournamentStageSession.is_qualifier.is_(False),
            )
            .exists()
        )

        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def create_one(self, *, payload: TournamentInsertDTO) -> Tournament:
        row = Tournament(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._load_banned_cars(row)
        return row

    async def update_one(
        self, *, id: UUID, payload: TournamentUpdateDTO
    ) -> Tournament | None:
        # One statement instead of SELECT + UPDATE. `updated_at` is bumped even
        # when the values did not change.
        stmt = (
            sa.update(Tournament)
            .where(Tournament.id == id)
            .values(**payload.model_dump(exclude_unset=True))
            .returning(Tournament)
            .options(_banned_cars_option())
            .execution_options(populate_existing=True)
        )
        result = await self._guard(self._db.execute(stmt))
        return result.scalar_one_or_none()

    async def delete_one(self, *, id: UUID) -> Tournament | None:
        row = await self.get_one(id=id)

        if row is None:
            return None

        await self._load_banned_cars(row)
        await self._db.delete(row)
        await self._flush()
        return row
