from typing import Annotated

from fastapi import Depends

from app.catalog_images.repository import CatalogImageRepository
from app.catalog_images.service import CatalogImageService
from app.core.storage.catalog import CatalogStorageDep


def make_catalog_image_service(
    repo: Annotated[CatalogImageRepository, Depends()],
    storage: CatalogStorageDep,
) -> CatalogImageService:
    return CatalogImageService(repo, storage)


type CatalogImageServiceDep = Annotated[
    CatalogImageService, Depends(make_catalog_image_service)
]
