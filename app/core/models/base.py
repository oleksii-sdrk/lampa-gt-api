from collections.abc import Sequence
from datetime import datetime
from typing import Any, ClassVar
from uuid import UUID, uuid4

from sqlalchemy import ColumnElement, DateTime, false, func, text
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
)


class Base(DeclarativeBase):
    pass


class UUIDPKMixin:
    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )


class CreatedAtMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class UpdatedAtMixin:
    # Fetch `updated_at` with `UPDATE ... RETURNING` instead of leaving it
    # expired, which in async code fails on access (MissingGreenlet).
    __mapper_args__: ClassVar[dict[str, Any]] = {"eager_defaults": True}

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class TimestampMixin(UpdatedAtMixin, CreatedAtMixin): ...


class ArchivableMixin:
    """Catalog rows are never deleted: a removed game item is archived instead,
    so that past tournaments can still refer to it."""

    is_archived: Mapped[bool] = mapped_column(server_default=false())

    @classmethod
    def archived_filter(
        cls,
        include_archived: bool,
    ) -> Sequence[ColumnElement[bool]]:
        if include_archived:
            return []
        return [cls.is_archived.is_(False)]
