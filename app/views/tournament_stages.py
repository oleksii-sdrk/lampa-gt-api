from uuid import UUID

from app.tournament_stages.schemas import TournamentStagePublicDTO
from app.views.tournament_stage_sessions import TournamentStageSessionViewDTO


class TournamentStageViewDTO(TournamentStagePublicDTO):
    pass


class TournamentStageDetailViewDTO(TournamentStageViewDTO):
    sessions: list[TournamentStageSessionViewDTO]
    confirmed_participant_ids: list[UUID]
