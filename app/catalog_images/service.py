from uuid import UUID

from fastapi import UploadFile

from app.catalog_images.exceptions import (
    ImageTooLargeError,
    ImageTypeUnsupportedError,
)
from app.catalog_images.kinds import CatalogEntity, CatalogImageKind
from app.catalog_images.repository import CatalogImageRepository
from app.core.storage.catalog import CatalogStorage

IMAGE_TYPES = frozenset({"image/png", "image/jpeg", "image/webp"})
MAX_IMAGE_MB = 2


class CatalogImageService:
    """Puts an entity's image into the bucket and takes it out, and keeps the
    entity's flag in step."""

    def __init__(self, repo: CatalogImageRepository, storage: CatalogStorage):
        self._repo = repo
        self._storage = storage

    async def _get(self, kind: CatalogImageKind, id: UUID) -> CatalogEntity:
        row = await self._repo.get(kind, id)

        if row is None:
            raise kind.not_found()

        return row

    async def upload(
        self, kind: CatalogImageKind, id: UUID, file: UploadFile
    ) -> CatalogEntity:
        if file.content_type not in IMAGE_TYPES:
            raise ImageTypeUnsupportedError()

        content = await file.read(MAX_IMAGE_MB * 1024 * 1024 + 1)

        if len(content) > MAX_IMAGE_MB * 1024 * 1024:
            raise ImageTooLargeError(MAX_IMAGE_MB)

        row = await self._get(kind, id)
        await self._storage.put(kind.path(row), content, file.content_type)
        await self._repo.set_flag(kind, row, True)
        return row

    async def remove(self, kind: CatalogImageKind, id: UUID) -> CatalogEntity:
        row = await self._get(kind, id)
        await self._storage.remove(kind.path(row))
        await self._repo.set_flag(kind, row, False)
        return row

    async def copy_from(
        self, kind: CatalogImageKind, row: CatalogEntity, url: str
    ) -> None:
        """Copies the image GT7 has of a new entity. An entity without one
        is stored all the same; its image can be uploaded later."""
        if await self._storage.copy_from(url, kind.path(row)):
            await self._repo.set_flag(kind, row, True)
