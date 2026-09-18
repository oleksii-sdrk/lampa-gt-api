from datetime import datetime

from app.core.schemas.base import BaseDTO, IDMixin, TimestampMixin
from app.users.model import UserRole


class UserBaseDTO(BaseDTO):
    email: str
    psn_id: str

    display_name: str | None = None
    full_name: str | None = None
    location: str | None = None

    telegram_slug: str | None = None
    avatar_url: str | None = None
    youtube_url: str | None = None


class UserCreateDTO(UserBaseDTO):
    password_hash: str


class UserReadDTO(IDMixin, TimestampMixin, UserBaseDTO):
    is_active: bool
    verified_at: datetime | None
    role: UserRole


class UserReadWithCredentialsDTO(UserReadDTO):
    password_hash: str


class UserUpdateDTO(BaseDTO):
    email: str | None = None
    psn_id: str | None = None

    display_name: str | None = None
    full_name: str | None = None
    location: str | None = None

    telegram_slug: str | None = None
    avatar_url: str | None = None
    youtube_url: str | None = None
