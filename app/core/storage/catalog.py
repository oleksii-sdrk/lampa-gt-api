from collections.abc import AsyncGenerator
from datetime import datetime
from typing import Annotated

import httpx
from fastapi import Depends

from app.core.config import settings
from app.core.exceptions import ConfigurationError, UpstreamError

# The public bucket of the catalog's images: cars/, manufacturers/, tracks/
# and track_layouts/, each image under its entity's GT7 id. Every
# environment reads the bucket of its own Supabase project.
CATALOG_BUCKET = "catalog"

_STORAGE_URL = f"{settings.supabase_url}/storage/v1/object"


def catalog_image_url(path: str, version: datetime) -> str:
    """The public URL of an image. A new image takes the place of the old
    one, so the URL carries when its entity last changed: the browser and
    next/image ask for it again instead of showing the cached one."""
    return (
        f"{_STORAGE_URL}/public/{CATALOG_BUCKET}/{path}"
        f"?v={int(version.timestamp())}"
    )


class CatalogStorage:
    """Writes to the catalog bucket with the project's secret key; only the
    backend holds it."""

    def __init__(self, client: httpx.AsyncClient, secret_key: str):
        self._client = client
        self._headers = {"apikey": secret_key}

    async def put(self, path: str, content: bytes, content_type: str) -> None:
        response = await self._client.post(
            f"{_STORAGE_URL}/{CATALOG_BUCKET}/{path}",
            content=content,
            headers={
                **self._headers,
                "content-type": content_type,
                "x-upsert": "true",
            },
        )

        if response.status_code != 200:
            raise UpstreamError(
                f"Storage refused {path}: {response.status_code}"
            )

    async def remove(self, path: str) -> None:
        response = await self._client.delete(
            f"{_STORAGE_URL}/{CATALOG_BUCKET}/{path}", headers=self._headers
        )

        # Gone already is as good as removed.
        if response.status_code not in (200, 400, 404):
            raise UpstreamError(
                f"Storage could not remove {path}: {response.status_code}"
            )

    async def copy_from(self, url: str, path: str) -> bool:
        """Copies an image from elsewhere (GT7); whether there was one."""
        source = await self._client.get(url)

        if source.status_code != 200:
            return False

        await self.put(
            path,
            source.content,
            source.headers.get("content-type", "image/png"),
        )
        return True


async def get_catalog_storage() -> AsyncGenerator[CatalogStorage]:
    if not settings.supabase_secret_key:
        raise ConfigurationError("SUPABASE_SECRET_KEY is not set")

    async with httpx.AsyncClient(timeout=30) as client:
        yield CatalogStorage(client, settings.supabase_secret_key)


type CatalogStorageDep = Annotated[
    CatalogStorage, Depends(get_catalog_storage)
]
