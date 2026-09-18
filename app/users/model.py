from enum import StrEnum
from uuid import UUID

from sqlalchemy import Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models.base import Base, TimestampMixin
from app.core.models.supabase_auth import (
    auth_users,  # noqa: F401 -- registers auth.users for the ORM's FK resolution
)


class UserRole(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


class UserProfile(TimestampMixin, Base):
    """App-specific profile data for a Supabase Auth user.

    Identity (email, password) lives entirely in Supabase's auth.users,
    managed by Supabase Auth. This table only carries the fields the app
    itself needs, keyed by that same id.
    """

    __tablename__ = "user_profiles"

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("auth.users.id", ondelete="CASCADE"),
        primary_key=True,
    )

    psn_id: Mapped[str] = mapped_column(unique=True, index=True)

    display_name: Mapped[str | None] = mapped_column(unique=True)
    full_name: Mapped[str | None]
    location: Mapped[str | None]

    avatar_url: Mapped[str | None]
    telegram_slug: Mapped[str | None] = mapped_column(unique=True)
    youtube_url: Mapped[str | None] = mapped_column(unique=True)

    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"),
        default=UserRole.USER,
        server_default=UserRole.USER,
    )
