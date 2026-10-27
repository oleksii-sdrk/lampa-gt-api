from datetime import datetime

from app.core.storage.buckets import CATALOG_BUCKET
from app.core.storage.urls import public_image_url


def catalog_image_url(path: str, version: datetime) -> str:
    return public_image_url(CATALOG_BUCKET, path, version)
