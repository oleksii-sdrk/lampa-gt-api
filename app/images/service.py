from uuid import UUID

from fastapi import UploadFile

from app.core.exceptions import UpstreamError
from app.core.storage.client import StorageClient
from app.images.exceptions import ImageTooLargeError, ImageTypeUnsupportedError
from app.images.kinds import ImageEntity, ImageKind
from app.images.repository import ImageRepository

IMAGE_TYPES = frozenset({"image/png", "image/jpeg", "image/webp"})
MAX_IMAGE_MB = 2


class ImageService:
    """Puts an entity's image into its bucket and takes it out, and keeps the
    entity's flag in step."""

    def __init__(self, repo: ImageRepository, storage: StorageClient):
        self._repo = repo
        self._storage = storage

    async def _get[T: ImageEntity](self, kind: ImageKind[T], id: UUID) -> T:
        row = await self._repo.get(kind, id)

        if row is None:
            raise kind.not_found()

        return row

    async def upload[T: ImageEntity](
        self, kind: ImageKind[T], id: UUID, file: UploadFile
    ) -> T:
        if file.content_type not in IMAGE_TYPES:
            raise ImageTypeUnsupportedError()

        content = await file.read(MAX_IMAGE_MB * 1024 * 1024 + 1)

        if len(content) > MAX_IMAGE_MB * 1024 * 1024:
            raise ImageTooLargeError(MAX_IMAGE_MB)

        row = await self._get(kind, id)
        await self._storage.put(
            kind.bucket, kind.path(row), content, file.content_type
        )
        await self._repo.set_flag(kind, row, True)
        return row

    async def remove[T: ImageEntity](self, kind: ImageKind[T], id: UUID) -> T:
        row = await self._get(kind, id)
        await self._storage.remove(kind.bucket, kind.path(row))
        await self._repo.set_flag(kind, row, False)
        return row

    async def copy_from[T: ImageEntity](
        self, kind: ImageKind[T], row: T, url: str
    ) -> None:
        """Copies the image GT7 has of a new entity. An entity without one,
        or with one the bucket refuses (a type it does not take), is stored
        all the same; its image can be uploaded later."""
        try:
            copied = await self._storage.copy_from(
                url, kind.bucket, kind.path(row)
            )
        except UpstreamError:
            return

        if copied:
            await self._repo.set_flag(kind, row, True)
