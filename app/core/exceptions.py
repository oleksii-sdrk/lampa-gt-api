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


class CheckViolationError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT

    def __init__(
        self,
        constraint: str,
    ) -> None:
        super().__init__(f"Value violates the {constraint} constraint")


class ForeignKeyViolationError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT

    def __init__(self) -> None:
        super().__init__("Referenced record does not exist")


def map_db_error(err: Exception, *, entity_name: str) -> Exception:
    if isinstance(err, IntegrityError):
        orig = err.orig

        if orig is None:
            return err

        sqlstate = getattr(orig, "sqlstate", None)
        constraint = getattr(orig.__cause__, "constraint_name", None)

        if sqlstate == "23505":
            return DuplicateFieldError(constraint or "value")

        if sqlstate == "23514":
            return CheckViolationError(constraint or "check")

        if sqlstate == "23503":
            return ForeignKeyViolationError()

        return err

    if isinstance(err, StaleDataError):
        return NotFoundError(entity_name=entity_name)

    return err
