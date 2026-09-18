from uuid import UUID

from fastapi import status

from app.core.exceptions import AppError


class SessionNotFoundError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED

    def __init__(self) -> None:
        super().__init__("Session not found")


class SessionExpiredError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED

    def __init__(self) -> None:
        super().__init__("Session expired")


class SessionReuseDetectedError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED

    def __init__(self, *, user_id: UUID) -> None:
        self.user_id = user_id
        super().__init__("Session reuse detected")
