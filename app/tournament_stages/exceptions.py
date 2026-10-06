from app.core.exceptions import NotFoundError


class TournamentStageNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Tournament stage")
