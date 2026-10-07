from collections.abc import Mapping, Sequence
from typing import ClassVar
from uuid import UUID

from sqlalchemy import ColumnElement, delete, insert, select

from app.core.db.errors import ConstraintMessage
from app.tournament_participants.model import (
    TOURNAMENT_PARTICIPANT_PK,
    TOURNAMENT_STAGE_PARTICIPANT_PK,
    TOURNAMENT_STAGE_PARTICIPANT_REGISTRATION_FK,
    TournamentParticipant,
    TournamentStageParticipant,
)
from app.tournament_participants.service import (
    TournamentParticipantRepositoryABC,
    TournamentStageParticipantRepositoryABC,
)


class TournamentParticipantRepository(TournamentParticipantRepositoryABC):
    entity_name = "Tournament participant"

    constraint_messages: ClassVar[Mapping[str, ConstraintMessage]] = {
        TOURNAMENT_PARTICIPANT_PK: ConstraintMessage(
            code="already_registered",
            detail="You are already registered for this tournament",
        )
    }

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[TournamentParticipant]:
        stmt = (
            select(TournamentParticipant)
            .where(*filters)
            .order_by(TournamentParticipant.created_at)
            .limit(limit)
            .offset(offset)
        )
        result = await self._db.execute(stmt)
        return result.scalars().all()

    async def create_one(
        self, *, tournament_id: UUID, user_id: UUID
    ) -> TournamentParticipant:
        stmt = (
            insert(TournamentParticipant)
            .values(
                tournament_id=tournament_id,
                user_id=user_id,
            )
            .returning(TournamentParticipant)
        )
        result = await self._guard(self._db.execute(stmt))
        return result.scalar_one()

    async def delete_one(
        self, *, tournament_id: UUID, user_id: UUID
    ) -> TournamentParticipant | None:
        stmt = (
            delete(TournamentParticipant)
            .where(
                TournamentParticipant.user_id == user_id,
                TournamentParticipant.tournament_id == tournament_id,
            )
            .returning(TournamentParticipant)
        )
        result = await self._guard(self._db.execute(stmt))
        return result.scalar_one_or_none()


class TournamentStageParticipantRepository(
    TournamentStageParticipantRepositoryABC
):
    entity_name = "Tournament stage participant"

    constraint_messages: ClassVar[Mapping[str, ConstraintMessage]] = {
        TOURNAMENT_STAGE_PARTICIPANT_PK: ConstraintMessage(
            code="already_confirmed",
            detail="You already confirmed this stage",
        ),
        TOURNAMENT_STAGE_PARTICIPANT_REGISTRATION_FK: ConstraintMessage(
            code="tournament_registration_required",
            detail="Register for the tournament first",
        ),
    }

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[TournamentStageParticipant]:
        stmt = (
            select(TournamentStageParticipant)
            .where(*filters)
            .order_by(TournamentStageParticipant.created_at)
            .limit(limit)
            .offset(offset)
        )
        result = await self._db.execute(stmt)
        return result.scalars().all()

    async def create_one(
        self, *, tournament_id: UUID, stage_id: UUID, user_id: UUID
    ) -> TournamentStageParticipant:
        stmt = (
            insert(TournamentStageParticipant)
            .values(
                tournament_id=tournament_id,
                stage_id=stage_id,
                user_id=user_id,
            )
            .returning(TournamentStageParticipant)
        )
        result = await self._guard(self._db.execute(stmt))
        return result.scalar_one()

    async def delete_one(
        self, *, tournament_id: UUID, stage_id: UUID, user_id: UUID
    ) -> TournamentStageParticipant | None:
        stmt = (
            delete(TournamentStageParticipant)
            .where(
                TournamentStageParticipant.user_id == user_id,
                TournamentStageParticipant.stage_id == stage_id,
                TournamentStageParticipant.tournament_id == tournament_id,
            )
            .returning(TournamentStageParticipant)
        )
        result = await self._guard(self._db.execute(stmt))
        return result.scalar_one_or_none()
