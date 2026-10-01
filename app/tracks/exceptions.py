from app.core.exceptions import NotFoundError


class TrackNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Track")
