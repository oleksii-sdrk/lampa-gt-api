from app.stage_sessions.schemas import StageSessionReadDTO
from app.tournament_stages.schemas import TournamentStagePublicDTO


class TournamentStageViewDTO(TournamentStagePublicDTO):
    pass


class TournamentStageDetailViewDTO(TournamentStageViewDTO):
    sessions: list[StageSessionReadDTO]
