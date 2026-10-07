from app.tournaments.schemas import TournamentPublicDTO
from app.user_profiles.schemas import UserProfilePublicDTO
from app.views.cars import CarViewDTO
from app.views.tournament_stages import TournamentStageDetailViewDTO


class TournamentViewDTO(TournamentPublicDTO):
    banned_cars: list[CarViewDTO]


class TournamentDetailViewDTO(TournamentViewDTO):
    """A tournament with its whole tree: stages and their sessions."""

    stages: list[TournamentStageDetailViewDTO]
    participants: list[UserProfilePublicDTO]
