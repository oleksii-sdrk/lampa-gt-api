from fastapi import status
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import AppError, NotFoundError


class DuplicateFieldError(AppError):
    status_code = status.HTTP_409_CONFLICT

    def __init__(
        self,
        field: str,
    ) -> None:
        super().__init__(f"This {field} is already in use")


def map_integrity_error(err: IntegrityError) -> Exception:
    orig = err.orig

    if orig is None or getattr(orig, "sqlstate", None) != "23505":
        return err

    constraint = getattr(orig.__cause__, "constraint_name", None)

    if constraint is None:
        return DuplicateFieldError("value")

    return DuplicateFieldError(constraint)


class UserProfileNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="User profile")
