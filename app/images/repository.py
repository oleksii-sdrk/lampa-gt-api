from uuid import UUID

from sqlalchemy import func

from app.core.db.session import DBSessionDep
from app.images.kinds import ImageEntity, ImageKind


class ImageRepository:
    """Whether an entity's image is in its bucket."""

    def __init__(self, db: DBSessionDep):
        self._db = db

    async def get[T: ImageEntity](
        self, kind: ImageKind[T], id: UUID
    ) -> T | None:
        return await self._db.get(kind.model, id)

    async def set_flag[T: ImageEntity](
        self, kind: ImageKind[T], row: T, value: bool
    ) -> None:
        setattr(row, kind.flag, value)
        # Also when the flag stays as it was (a new image over the old one):
        # the image's URL carries the time, so it changes with the image.
        row.updated_at = func.now()
        await self._db.flush()
        await self._db.refresh(row)
