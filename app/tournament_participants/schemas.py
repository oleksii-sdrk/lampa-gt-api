from datetime import datetime
from uuid import UUID

from app.core.schemas.base import BaseDTO


class ParticipationBaseDTO(BaseDTO):
    user_id: UUID
    created_at: datetime


class TournamentParticipationPublicDTO(ParticipationBaseDTO):
    tournament_id: UUID


class TournamentStageParticipationPublicDTO(TournamentParticipationPublicDTO):
    stage_id: UUID
