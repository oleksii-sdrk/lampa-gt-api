from app.tournament_stage_sessions.schemas import TournamentStageSessionReadDTO
from app.views.cars import CarViewDTO
from app.views.track_layouts import TrackLayoutViewDTO


class TournamentStageSessionViewDTO(TournamentStageSessionReadDTO):
    track_layout: TrackLayoutViewDTO
    required_car: CarViewDTO | None
