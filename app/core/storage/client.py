from collections.abc import AsyncGenerator
from typing import Annotated

import httpx
from fastapi import Depends

from app.core.config import settings
from app.core.exceptions import ConfigurationError, UpstreamError
from app.core.storage.urls import STORAGE_URL


class StorageClient:
    """Writes to the project's buckets with its secret key; only the backend
    holds it."""

    def __init__(self, client: httpx.AsyncClient, secret_key: str):
        self._client = client
        self._headers = {"apikey": secret_key}

    async def put(
        self, bucket: str, path: str, content: bytes, content_type: str
    ) -> None:
        response = await self._client.post(
            f"{STORAGE_URL}/{bucket}/{path}",
            content=content,
            headers={
                **self._headers,
                "content-type": content_type,
                "x-upsert": "true",
            },
        )

        if response.status_code != 200:
            raise UpstreamError(
                f"Storage refused {bucket}/{path}: {response.status_code}"
            )

    async def remove(self, bucket: str, path: str) -> None:
        response = await self._client.delete(
            f"{STORAGE_URL}/{bucket}/{path}", headers=self._headers
        )

        # Gone already is as good as removed.
        if response.status_code not in (200, 400, 404):
            raise UpstreamError(
                f"Storage could not remove {bucket}/{path}: "
                f"{response.status_code}"
            )

    async def copy_from(self, url: str, bucket: str, path: str) -> bool:
        """Copies an image from elsewhere (GT7); whether there was one."""
        source = await self._client.get(url)

        if source.status_code != 200:
            return False

        await self.put(
            bucket,
            path,
            source.content,
            source.headers.get("content-type", "image/png"),
        )
        return True


async def get_storage_client() -> AsyncGenerator[StorageClient]:
    if not settings.supabase_secret_key:
        raise ConfigurationError("SUPABASE_SECRET_KEY is not set")

    async with httpx.AsyncClient(timeout=30) as client:
        yield StorageClient(client, settings.supabase_secret_key)


type StorageClientDep = Annotated[StorageClient, Depends(get_storage_client)]
