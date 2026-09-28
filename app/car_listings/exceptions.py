from app.core.exceptions import NotFoundError


class CarListingNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Car listing")
