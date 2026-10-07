from abc import abstractmethod
from datetime import UTC, datetime
from uuid import UUID

from app.core.repositories.base import BaseRepository
from app.tournament_participants.exceptions import (
    RegistrationClosedError,
    RegistrationNotFoundError,
    StageConfirmationNotFoundError,
    StageStartedError,
)
from app.tournament_participants.model import (
    TournamentParticipant,
    TournamentStageParticipant,
)
from app.tournament_participants.schemas import (
    TournamentParticipationPublicDTO,
    TournamentStageParticipationPublicDTO,
)
from app.tournament_stages.exceptions import (
    TournamentStageNotFoundError,
)
from app.tournaments.enums import TournamentStatus
from app.tournaments.exceptions import (
    TournamentNotFoundError,
)
from app.tournaments.service import TournamentRepositoryABC


class TournamentParticipantRepositoryABC(BaseRepository[TournamentParticipant]):
    @abstractmethod
    async def create_one(
        self, *, tournament_id: UUID, user_id: UUID
    ) -> TournamentParticipant: ...

    @abstractmethod
    async def delete_one(
        self, *, tournament_id: UUID, user_id: UUID
    ) -> TournamentParticipant | None: ...


class TournamentStageParticipantRepositoryABC(
    BaseRepository[TournamentStageParticipant]
):
    @abstractmethod
    async def create_one(
        self, *, tournament_id: UUID, stage_id: UUID, user_id: UUID
    ) -> TournamentStageParticipant: ...

    @abstractmethod
    async def delete_one(
        self, *, tournament_id: UUID, stage_id: UUID, user_id: UUID
    ) -> TournamentStageParticipant | None: ...


class ParticipantService:
    def __init__(
        self,
        *,
        tournament_repo: TournamentRepositoryABC,
        tournament_participant_repo: TournamentParticipantRepositoryABC,
        stage_participant_repo: TournamentStageParticipantRepositoryABC,
    ):
        self.tournament_repo = tournament_repo
        self.tournament_participant_repo = tournament_participant_repo
        self.stage_participant_repo = stage_participant_repo

    async def _require_tournament_registration_open(
        self,
        *,
        tournament_id: UUID,
    ) -> None:
        tournament = await self.tournament_repo.get_one(id=tournament_id)

        if tournament is None:
            raise TournamentNotFoundError()

        if tournament.status != TournamentStatus.PUBLISHED:
            raise RegistrationClosedError()

    async def _require_stage_confirmation_open(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
    ) -> None:
        tournament = await self.tournament_repo.get_one_with_stages(
            id=tournament_id,
        )

        if tournament is None:
            raise TournamentNotFoundError()

        if tournament.status != TournamentStatus.PUBLISHED:
            raise RegistrationClosedError()

        stage = next((s for s in tournament.stages if s.id == stage_id), None)

        if stage is None:
            raise TournamentStageNotFoundError()

        if stage.starts_at <= datetime.now(UTC):
            raise StageStartedError()

    async def add_tournament_participant(
        self,
        *,
        tournament_id: UUID,
        user_id: UUID,
    ) -> TournamentParticipationPublicDTO:
        await self._require_tournament_registration_open(
            tournament_id=tournament_id,
        )
        row = await self.tournament_participant_repo.create_one(
            tournament_id=tournament_id,
            user_id=user_id,
        )

        return TournamentParticipationPublicDTO.model_validate(row)

    async def remove_tournament_participant(
        self,
        *,
        tournament_id: UUID,
        user_id: UUID,
    ) -> TournamentParticipationPublicDTO:
        await self._require_tournament_registration_open(
            tournament_id=tournament_id,
        )
        row = await self.tournament_participant_repo.delete_one(
            tournament_id=tournament_id,
            user_id=user_id,
        )

        if row is None:
            raise RegistrationNotFoundError()

        return TournamentParticipationPublicDTO.model_validate(row)

    async def add_stage_participant(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
        user_id: UUID,
    ) -> TournamentStageParticipationPublicDTO:
        await self._require_stage_confirmation_open(
            tournament_id=tournament_id,
            stage_id=stage_id,
        )
        row = await self.stage_participant_repo.create_one(
            tournament_id=tournament_id,
            stage_id=stage_id,
            user_id=user_id,
        )

        return TournamentStageParticipationPublicDTO.model_validate(row)

    async def remove_stage_participant(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
        user_id: UUID,
    ) -> TournamentStageParticipationPublicDTO:
        await self._require_stage_confirmation_open(
            tournament_id=tournament_id,
            stage_id=stage_id,
        )
        row = await self.stage_participant_repo.delete_one(
            tournament_id=tournament_id,
            stage_id=stage_id,
            user_id=user_id,
        )

        if row is None:
            raise StageConfirmationNotFoundError()

        return TournamentStageParticipationPublicDTO.model_validate(row)
