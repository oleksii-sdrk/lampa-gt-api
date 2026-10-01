from app.core.exceptions import NotFoundError


class TrackLayoutNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Track layout")
