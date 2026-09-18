from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models.base import Base, TimestampMixin, UUIDPKMixin


class UserRole(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


class User(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "users"

    password_hash: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True, index=True)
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

    is_active: Mapped[bool] = mapped_column(default=True, server_default="true")
    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
