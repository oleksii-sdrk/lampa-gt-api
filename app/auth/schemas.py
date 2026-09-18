from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import ConfigDict, EmailStr, StringConstraints

from app.core.schemas.base import BaseDTO
from app.users.schemas import UserProfileReadDTO

type PasswordStr = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=12,
        max_length=128,
    ),
]
type NormalizedEmailStr = Annotated[
    EmailStr,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
    ),
]


class SignUpPayloadDTO(BaseDTO):
    model_config = ConfigDict(extra="forbid")

    email: NormalizedEmailStr
    password: PasswordStr


class SignInPayloadDTO(BaseDTO):
    model_config = ConfigDict(extra="forbid")

    email: NormalizedEmailStr
    password: PasswordStr


class RefreshOperationDTO(BaseDTO):
    refresh_token: str


class LogoutOperationDTO(BaseDTO):
    access_token: str
    refresh_token: str


class AuthTokenPair(BaseDTO):
    access_token: str
    refresh_token: str


class AuthResult(BaseDTO):
    user_id: UUID
    tokens: AuthTokenPair


class CurrentUserDTO(BaseDTO):
    user_id: UUID
    profile: UserProfileReadDTO | None


class AuthCookies(StrEnum):
    ACCESS_TOKEN = "access_token"
    REFRESH_TOKEN = "refresh_token"
