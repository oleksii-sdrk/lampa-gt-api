from uuid import UUID

from sqlalchemy import func

from app.catalog_images.kinds import CatalogEntity, CatalogImageKind
from app.core.db.session import DBSessionDep


class CatalogImageRepository:
    """Whether an entity's image is in the bucket."""

    def __init__(self, db: DBSessionDep):
        self._db = db

    async def get(
        self, kind: CatalogImageKind, id: UUID
    ) -> CatalogEntity | None:
        return await self._db.get(kind.model, id)

    async def set_flag(
        self, kind: CatalogImageKind, row: CatalogEntity, value: bool
    ) -> None:
        setattr(row, kind.flag, value)
        # Also when the flag stays as it was (a new image over the old one):
        # the image's URL carries the time, so it changes with the image.
        row.updated_at = func.now()
        await self._db.flush()
        await self._db.refresh(row)
