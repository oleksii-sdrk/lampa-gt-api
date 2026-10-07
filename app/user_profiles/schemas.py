from typing import Annotated
from uuid import UUID

from pydantic import StringConstraints

from app.core.schemas.base import BaseDTO, BasePatchDTO, TimestampMixin
from app.user_profiles.model import UserRole

type PsnIdStr = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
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


class UserProfileBaseDTO(BaseDTO):
    psn_id: PsnIdStr

    display_name: DisplayNameStr = None
    full_name: str | None = None
    location: str | None = None

    avatar_url: str | None = None
    youtube_url: str | None = None
    telegram_slug: str | None = None


class UserProfilePublicDTO(BaseDTO):
    user_id: UUID

    psn_id: PsnIdStr
    display_name: DisplayNameStr = None
    avatar_url: str | None = None
    youtube_url: str | None = None

    has_telegram: bool


class UserProfileCreateDTO(UserProfileBaseDTO):
    user_id: UUID


class UserProfileReadDTO(TimestampMixin, UserProfileBaseDTO):
    user_id: UUID
    role: UserRole


class UserProfileUpdateDTO(BasePatchDTO):
    nullable_fields = frozenset(
        {
            "display_name",
            "full_name",
            "location",
            "telegram_slug",
            "avatar_url",
            "youtube_url",
        }
    )

    psn_id: PsnIdStr | None = None

    display_name: DisplayNameStr = None
    full_name: str | None = None
    location: str | None = None

    telegram_slug: str | None = None
    avatar_url: str | None = None
    youtube_url: str | None = None
