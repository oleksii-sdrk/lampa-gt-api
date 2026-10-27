from enum import StrEnum
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models.base import Base, TimestampMixin
from app.core.storage.buckets import AVATARS_BUCKET
from app.core.storage.urls import public_image_url


class UserRole(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


class UserProfile(TimestampMixin, Base):
    """App-specific profile data for a Supabase Auth user.

    Identity (email, password) lives entirely in Supabase's auth.users,
    managed by Supabase Auth. This table only carries the fields the app
    itself needs, keyed by that same id.

    There is no DB-level FK to auth.users -- it lives in a different
    schema that isn't part of this app's SQLAlchemy metadata. Cleanup
    when a user is deleted is handled by a `security definer` trigger
    on auth.users (see the migration that creates it), which is
    Supabase's documented alternative to an ON DELETE CASCADE FK.
    """

    __tablename__ = "user_profiles"
    __table_args__ = (
        sa.CheckConstraint(
            "char_length(btrim(psn_id)) > 0",
            name="ck_user_profiles_psn_id_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(display_name)) > 0",
            name="ck_user_profiles_display_name_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(telegram_slug)) > 0",
            name="ck_user_profiles_telegram_slug_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(full_name)) > 0",
            name="ck_user_profiles_full_name_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(location)) > 0",
            name="ck_user_profiles_location_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(youtube_url)) > 0",
            name="ck_user_profiles_youtube_url_not_blank",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True
    )

    psn_id: Mapped[str | None] = mapped_column(
        sa.Text, unique=True, index=True
    )

    display_name: Mapped[str | None] = mapped_column(sa.Text, unique=True)
    full_name: Mapped[str | None] = mapped_column(sa.Text)
    location: Mapped[str | None] = mapped_column(sa.Text)

    telegram_slug: Mapped[str | None] = mapped_column(sa.Text, unique=True)
    youtube_url: Mapped[str | None] = mapped_column(sa.Text, unique=True)

    # Whether the `avatars` bucket has the user's avatar.
    has_avatar: Mapped[bool] = mapped_column(server_default=sa.false())

    role: Mapped[UserRole] = mapped_column(
        sa.Enum(UserRole, name="user_role"),
        default=UserRole.USER,
        server_default=UserRole.USER,
    )

    @property
    def avatar_url(self) -> str | None:
        if not self.has_avatar:
            return None

        return public_image_url(
            AVATARS_BUCKET, f"{self.user_id}.png", self.updated_at
        )

    @property
    def has_telegram(self) -> bool:
        return self.telegram_slug is not None and len(self.telegram_slug) != 0

    @property
    def is_complete(self) -> bool:
        return (
            self.psn_id is not None
            and self.display_name is not None
            and self.telegram_slug is not None
        )
