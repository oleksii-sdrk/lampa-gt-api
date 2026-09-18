from enum import StrEnum
from typing import Annotated

from pydantic import ConfigDict, EmailStr, StringConstraints

from app.core.schemas.base import BaseDTO
from app.security.tokens import AuthTokenPair
from app.users.schemas import UserReadDTO

type PasswordStr = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=12,
        max_length=128,
    ),
]
type PsnIdStr = Annotated[
    str,
    StringConstraints(
        min_length=3,
        max_length=128,
    ),
]
type DisplayNameStr = Annotated[
    str | None,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=16,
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
    psn_id: PsnIdStr
    display_name: DisplayNameStr = None


class SignUpOperationDTO(SignUpPayloadDTO):
    pass


class SignInPayloadDTO(BaseDTO):
    model_config = ConfigDict(extra="forbid")

    email: NormalizedEmailStr
    password: PasswordStr


class SignInOperationDTO(SignInPayloadDTO):
    ip: str
    user_agent: str


class RefreshOperationDTO(BaseDTO):
    raw_refresh_token: str
    ip: str
    user_agent: str


class LogoutOperationDTO(BaseDTO):
    raw_refresh_token: str


class SignInResult(BaseDTO):
    user: UserReadDTO
    tokens: AuthTokenPair


class RefreshResult(SignInResult):
    pass


class AuthCookies(StrEnum):
    ACCESS_TOKEN = "access_token"
    REFRESH_TOKEN = "refresh_token"
