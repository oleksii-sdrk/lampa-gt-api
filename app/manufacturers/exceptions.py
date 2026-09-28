from app.core.exceptions import NotFoundError


class ManufacturerNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Manufacturer")
