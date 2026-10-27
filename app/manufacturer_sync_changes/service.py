from collections.abc import Sequence
from uuid import UUID

from app.catalog_images.kinds import MANUFACTURER_LOGO
from app.catalog_images.service import CatalogImageService
from app.manufacturer_sync_changes.enums import ManufacturerSyncChangeKind
from app.manufacturer_sync_changes.exceptions import (
    ManufacturerCountryRequiredError,
    ManufacturerSyncChangeNotFoundError,
)
from app.manufacturer_sync_changes.model import ManufacturerSyncChange
from app.manufacturer_sync_changes.repository import (
    ManufacturerSyncChangeRepository,
)
from app.manufacturer_sync_changes.schemas import (
    ManufacturerSyncApproveDTO,
    ManufacturerSyncChangeViewDTO,
)
from app.manufacturers.derived import gt7_manufacturer_logo_url
from app.manufacturers.enums import Country
from app.manufacturers.exceptions import ManufacturerNotFoundError
from app.manufacturers.model import Manufacturer
from app.manufacturers.schemas import (
    ManufacturerCreateDTO,
    ManufacturerReadDTO,
    ManufacturerUpdateDTO,
)
from app.manufacturers.service import ManufacturerRepositoryABC


class ManufacturerSyncChangeService:
    """Approving writes a staged change into `manufacturers` through the
    manufacturers' own repository, so its rules (unique brand and external
    id) apply as to a manual edit. A new manufacturer takes GT7's logo into
    the catalog bucket along. Approved or rejected, the change goes."""

    def __init__(
        self,
        changes: ManufacturerSyncChangeRepository,
        manufacturers: ManufacturerRepositoryABC,
        images: CatalogImageService,
    ):
        self._changes = changes
        self._manufacturers = manufacturers
        self._images = images

    async def get_many(self) -> list[ManufacturerSyncChangeViewDTO]:
        rows = await self._changes.get_many()
        return [ManufacturerSyncChangeViewDTO.model_validate(r) for r in rows]

    async def _get_one(self, id: UUID) -> ManufacturerSyncChange:
        change = await self._changes.get_one(id=id)

        if change is None:
            raise ManufacturerSyncChangeNotFoundError()

        return change

    async def _create(
        self, change: ManufacturerSyncChange, country: Country | None
    ) -> Manufacturer:
        if country is None:
            raise ManufacturerCountryRequiredError()

        row = await self._manufacturers.create_one(
            payload=ManufacturerCreateDTO(
                external_id=change.external_id,
                brand=change.brand,
                country=country,
            )
        )
        await self._images.copy_from(
            MANUFACTURER_LOGO,
            row,
            gt7_manufacturer_logo_url(change.external_id),
        )
        return row

    async def _update(
        self, change: ManufacturerSyncChange, country: Country | None
    ) -> Manufacturer:
        # A country neither GT7 nor the admin gives stays as it is.
        patch: dict[str, object] = {"brand": change.brand}
        if country is not None:
            patch["country"] = country

        # An update always points at a stored manufacturer (a CHECK says so);
        # deleting that would have taken the change with it.
        row = (
            await self._manufacturers.update_one(
                id=change.manufacturer_id,
                payload=ManufacturerUpdateDTO.model_validate(patch),
            )
            if change.manufacturer_id
            else None
        )
        if row is None:
            raise ManufacturerNotFoundError()

        return row

    async def _apply(
        self, change: ManufacturerSyncChange, country: Country | None
    ) -> ManufacturerReadDTO:
        country = country or change.country
        row = (
            await self._create(change, country)
            if change.kind == ManufacturerSyncChangeKind.CREATE
            else await self._update(change, country)
        )

        await self._changes.delete(change)
        return ManufacturerReadDTO.model_validate(row)

    async def approve_one(
        self, *, id: UUID, payload: ManufacturerSyncApproveDTO
    ) -> ManufacturerReadDTO:
        return await self._apply(await self._get_one(id), payload.country)

    async def approve_many(
        self, *, ids: Sequence[UUID]
    ) -> list[ManufacturerReadDTO]:
        """All or none: the request's transaction rolls back on the first one
        that fails, e.g. a new manufacturer GT7 gives no country."""
        return [
            await self._apply(change, None)
            for change in await self._changes.get_many(ids=ids)
        ]

    async def reject_one(self, *, id: UUID) -> ManufacturerSyncChangeViewDTO:
        change = await self._get_one(id)
        rejected = ManufacturerSyncChangeViewDTO.model_validate(change)
        await self._changes.delete(change)
        return rejected

    async def reject_many(
        self, *, ids: Sequence[UUID]
    ) -> list[ManufacturerSyncChangeViewDTO]:
        rejected: list[ManufacturerSyncChangeViewDTO] = []

        for change in await self._changes.get_many(ids=ids):
            rejected.append(
                ManufacturerSyncChangeViewDTO.model_validate(change)
            )
            await self._changes.delete(change)

        return rejected
