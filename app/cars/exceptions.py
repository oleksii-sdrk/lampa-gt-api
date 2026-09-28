from app.core.exceptions import NotFoundError


class CarNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Car")
