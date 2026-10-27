from collections.abc import Sequence
from uuid import UUID

from app.car_sync_changes.enums import CarSyncChangeKind
from app.car_sync_changes.exceptions import (
    CarCreateNeedsOwnApprovalError,
    CarManufacturerNotApprovedError,
    CarSyncChangeNotFoundError,
)
from app.car_sync_changes.model import CarSyncChange
from app.car_sync_changes.repository import CarSyncChangeRepository
from app.car_sync_changes.schemas import (
    CarSyncApproveDTO,
    CarSyncChangeViewDTO,
)
from app.cars.derived import gt7_car_thumbnail_url
from app.cars.exceptions import CarNotFoundError
from app.cars.model import Car
from app.cars.schemas import CarCreateDTO, CarReadDTO, CarUpdateDTO
from app.cars.service import CarRepositoryABC
from app.catalog_images.kinds import CAR_IMAGE
from app.catalog_images.service import CatalogImageService

# The snapshot as a car's fields; the manufacturer is resolved separately.
_SNAPSHOT_FIELDS = (
    "model",
    "pp",
    "group",
    "is_vgt",
    "drivetrain",
    "aspiration",
    "displacement",
    "hp_power",
    "hp_power_rpm",
    "max_torque",
    "max_torque_rpm",
    "weight",
    "length",
    "width",
    "height",
)


class CarSyncChangeService:
    """Approving writes a staged change into `cars` through the cars' own
    repository, so its rules apply as to a manual edit. A new car takes GT7's
    image into the catalog bucket along. Approved or rejected, the change
    goes."""

    def __init__(
        self,
        changes: CarSyncChangeRepository,
        cars: CarRepositoryABC,
        images: CatalogImageService,
    ):
        self._changes = changes
        self._cars = cars
        self._images = images

    async def get_many(self) -> list[CarSyncChangeViewDTO]:
        rows = await self._changes.get_many()
        return [CarSyncChangeViewDTO.model_validate(row) for row in rows]

    async def _get_one(self, id: UUID) -> CarSyncChange:
        change = await self._changes.get_one(id=id)

        if change is None:
            raise CarSyncChangeNotFoundError()

        return change

    async def _snapshot(self, change: CarSyncChange) -> dict[str, object]:
        """GT7's car, with its manufacturer as stored: a new manufacturer
        has to be approved first."""
        manufacturer_id = (
            await self._changes.get_manufacturer_id(
                external_id=change.manufacturer_external_id
            )
            if change.manufacturer_external_id is not None
            else None
        )

        if manufacturer_id is None:
            raise CarManufacturerNotApprovedError()

        return {
            "manufacturer_id": manufacturer_id,
            **{name: getattr(change, name) for name in _SNAPSHOT_FIELDS},
        }

    async def _patch(self, change: CarSyncChange, values: dict) -> Car:
        # A change that is not a create always points at a stored car (a
        # CHECK says so); deleting that would have taken the change with it.
        row = (
            await self._cars.update_one(
                id=change.car_id, payload=CarUpdateDTO.model_validate(values)
            )
            if change.car_id
            else None
        )
        if row is None:
            raise CarNotFoundError()

        return row

    async def _apply(
        self, change: CarSyncChange, payload: CarSyncApproveDTO
    ) -> CarReadDTO:
        # The admin's price goes along only when it was sent.
        price = payload.model_dump(include=payload.model_fields_set)

        match change.kind:
            case CarSyncChangeKind.CREATE:
                row = await self._cars.create_one(
                    payload=CarCreateDTO.model_validate(
                        {
                            "external_id": change.external_id,
                            **await self._snapshot(change),
                            **price,
                        }
                    )
                )
                await self._images.copy_from(
                    CAR_IMAGE, row, gt7_car_thumbnail_url(change.external_id)
                )
            case CarSyncChangeKind.UPDATE:
                row = await self._patch(
                    change, {**await self._snapshot(change), **price}
                )
            case CarSyncChangeKind.ARCHIVE:
                row = await self._patch(change, {"is_archived": True, **price})
            case CarSyncChangeKind.RESTORE:
                row = await self._patch(
                    change,
                    {
                        **await self._snapshot(change),
                        "is_archived": False,
                        **price,
                    },
                )

        await self._changes.delete(change)
        return CarReadDTO.model_validate(row)

    async def approve_one(
        self, *, id: UUID, payload: CarSyncApproveDTO
    ) -> CarReadDTO:
        return await self._apply(await self._get_one(id), payload)

    async def approve_many(self, *, ids: Sequence[UUID]) -> list[CarReadDTO]:
        """All or none, and never a new car: each of those is approved on its
        own, so that the admin sees to its price, which GT7 does not have."""
        changes = await self._changes.get_many(ids=ids)

        if any(c.kind == CarSyncChangeKind.CREATE for c in changes):
            raise CarCreateNeedsOwnApprovalError()

        return [
            await self._apply(change, CarSyncApproveDTO())
            for change in changes
        ]

    async def reject_one(self, *, id: UUID) -> CarSyncChangeViewDTO:
        change = await self._get_one(id)
        rejected = CarSyncChangeViewDTO.model_validate(change)
        await self._changes.delete(change)
        return rejected

    async def reject_many(
        self, *, ids: Sequence[UUID]
    ) -> list[CarSyncChangeViewDTO]:
        rejected: list[CarSyncChangeViewDTO] = []

        for change in await self._changes.get_many(ids=ids):
            rejected.append(CarSyncChangeViewDTO.model_validate(change))
            await self._changes.delete(change)

        return rejected
