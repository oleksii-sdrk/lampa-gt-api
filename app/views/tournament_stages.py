from uuid import UUID

from app.tournament_stage_sessions.schemas import TournamentStageSessionReadDTO
from app.tournament_stages.schemas import TournamentStagePublicDTO


class TournamentStageViewDTO(TournamentStagePublicDTO):
    pass


class TournamentStageDetailViewDTO(TournamentStageViewDTO):
    sessions: list[TournamentStageSessionReadDTO]
    confirmed_participant_ids: list[UUID]
