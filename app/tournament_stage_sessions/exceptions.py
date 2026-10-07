from app.core.exceptions import NotFoundError


class TournamentStageSessionNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Tournament stage session")
