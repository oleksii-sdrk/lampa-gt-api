from fastapi import status

from app.core.exceptions import AppError


class InvalidCredentialsError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED

    def __init__(self) -> None:
        super().__init__("Invalid credentials")


class InvalidRefreshTokenError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED

    def __init__(self) -> None:
        super().__init__("Invalid token")
