from fastapi import status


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
