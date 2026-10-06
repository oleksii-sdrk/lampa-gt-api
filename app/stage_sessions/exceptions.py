from app.core.exceptions import NotFoundError


class StageSessionNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Stage session")
