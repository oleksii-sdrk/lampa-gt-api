from typing import Annotated

from fastapi import Depends

from app.core.storage.client import StorageClientDep
from app.images.repository import ImageRepository
from app.images.service import ImageService


def make_image_service(
    repo: Annotated[ImageRepository, Depends()],
    storage: StorageClientDep,
) -> ImageService:
    return ImageService(repo, storage)


type ImageServiceDep = Annotated[ImageService, Depends(make_image_service)]
