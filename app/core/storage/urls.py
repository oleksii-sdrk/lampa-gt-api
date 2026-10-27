from datetime import datetime

from app.core.config import settings

STORAGE_URL = f"{settings.supabase_url}/storage/v1/object"


def public_image_url(bucket: str, path: str, version: datetime) -> str:
    """The public URL of an image. A new image takes the place of the old
    one, so the URL carries when its owner last changed: the browser and
    next/image ask for it again instead of showing the cached one."""
    return f"{STORAGE_URL}/public/{bucket}/{path}?v={int(version.timestamp())}"
