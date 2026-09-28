from fastapi import status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError


class AppError(Exception):
    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(
        self,
        detail: str = "Bad request",
    ) -> None:
        self.detail = detail
        super().__init__(detail)


class UnauthorizedError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED

    def __init__(
        self,
        detail: str = "Not authenticated",
    ) -> None:
        super().__init__(detail)


class ForbiddenError(AppError):
    status_code = status.HTTP_403_FORBIDDEN

    def __init__(
        self,
        detail: str = "Forbidden",
    ) -> None:
        super().__init__(detail)


class NotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND

    def __init__(
        self,
        entity_name: str,
    ) -> None:
        super().__init__(f"{entity_name} not found")


class DuplicateFieldError(AppError):
    status_code = status.HTTP_409_CONFLICT

    def __init__(
        self,
        field: str,
    ) -> None:
        super().__init__(f"This {field} is already in use")


def map_db_error(err: Exception, *, entity_name: str) -> Exception:
    if isinstance(err, IntegrityError):
        orig = err.orig

        if orig is None or getattr(orig, "sqlstate", None) != "23505":
            return err

        constraint = getattr(orig.__cause__, "constraint_name", None)

        if constraint is None:
            return DuplicateFieldError("value")

        return DuplicateFieldError(constraint)

    if isinstance(err, StaleDataError):
        return NotFoundError(entity_name=entity_name)

    return err
