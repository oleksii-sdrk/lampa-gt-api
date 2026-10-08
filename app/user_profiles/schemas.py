from typing import Annotated
from uuid import UUID

from pydantic import StringConstraints

from app.core.schemas.base import (
    BaseDTO,
    BasePatchDTO,
    NonEmptyString,
    TimestampMixin,
)
from app.user_profiles.model import UserRole

type PsnIdStr = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=3, max_length=128),
]
type DisplayNameStr = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=3, max_length=16),
]


class UserProfilePublicDTO(BaseDTO):
    user_id: UUID

    psn_id: str | None
    display_name: str | None
    avatar_url: str | None
    youtube_url: str | None
    role: UserRole

    has_telegram: bool
    is_complete: bool


class UserProfileCreateDTO(BaseDTO):
    user_id: UUID


class UserProfileReadDTO(TimestampMixin, BaseDTO):
    user_id: UUID
    role: UserRole

    psn_id: str | None
    display_name: str | None
    telegram_slug: str | None
    full_name: str | None
    location: str | None
    avatar_url: str | None
    youtube_url: str | None

    is_complete: bool


class UserProfileUpdateDTO(BasePatchDTO):
    # The profile row always exists, so the fields needed for `is_complete`
    # can be set but not cleared; the rest may be cleared with an explicit null.
    nullable_fields = frozenset(
        {"full_name", "location", "avatar_url", "youtube_url"}
    )

    psn_id: PsnIdStr | None = None
    display_name: DisplayNameStr | None = None
    telegram_slug: NonEmptyString | None = None

    full_name: NonEmptyString | None = None
    location: NonEmptyString | None = None
    avatar_url: NonEmptyString | None = None
    youtube_url: NonEmptyString | None = None
