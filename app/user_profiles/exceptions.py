from app.core.exceptions import ForbiddenError, NotFoundError


class UserProfileNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="User profile")


class ProfileIncompleteError(ForbiddenError):
    code = "profile_required"

    def __init__(self):
        super().__init__("Complete profile required for this action")
