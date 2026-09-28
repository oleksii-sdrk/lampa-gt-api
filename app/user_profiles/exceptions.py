from app.core.exceptions import NotFoundError


class UserProfileNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="User profile")
