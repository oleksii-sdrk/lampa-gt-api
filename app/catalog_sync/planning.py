from collections.abc import Sequence

from app.car_sync_changes.enums import CarSyncChangeKind
from app.catalog_sync.schemas import (
    CarSyncChangePlan,
    ManufacturerSyncChangePlan,
    StoredCarDTO,
    StoredManufacturerDTO,
)
from app.gt7_catalog.schemas import Gt7CarDTO, Gt7ManufacturerDTO
from app.manufacturer_sync_changes.enums import ManufacturerSyncChangeKind

# What GT7 owns of a car; the rest (price, archiving) is the admin's.
_CAR_FIELDS = tuple(
    name for name in Gt7CarDTO.model_fields if name != "external_id"
)


def plan_manufacturer_changes(
    gt7_manufacturers: Sequence[Gt7ManufacturerDTO],
    stored_manufacturers: Sequence[StoredManufacturerDTO],
) -> list[ManufacturerSyncChangePlan]:
    """A manufacturer missing from GT7 needs nothing: whether it is archived
    follows from its cars."""
    stored_by_external_id = {m.external_id: m for m in stored_manufacturers}
    plans: list[ManufacturerSyncChangePlan] = []

    for snapshot in gt7_manufacturers:
        stored = stored_by_external_id.get(snapshot.external_id)

        if stored is None:
            plans.append(
                ManufacturerSyncChangePlan(
                    kind=ManufacturerSyncChangeKind.CREATE,
                    manufacturer_id=None,
                    snapshot=snapshot,
                )
            )
            continue

        # A country GT7 does not know is not a change: the admin's stays.
        country_changed = (
            snapshot.country is not None and snapshot.country != stored.country
        )

        if snapshot.brand != stored.brand or country_changed:
            plans.append(
                ManufacturerSyncChangePlan(
                    kind=ManufacturerSyncChangeKind.UPDATE,
                    manufacturer_id=stored.id,
                    snapshot=snapshot,
                )
            )

    return plans


def _differs(stored: StoredCarDTO, snapshot: Gt7CarDTO) -> bool:
    return any(
        getattr(stored, name) != getattr(snapshot, name)
        for name in _CAR_FIELDS
    )


def plan_car_changes(
    gt7_cars: Sequence[Gt7CarDTO],
    stored_cars: Sequence[StoredCarDTO],
) -> list[CarSyncChangePlan]:
    gt7_by_external_id = {c.external_id: c for c in gt7_cars}
    stored_by_external_id = {c.external_id: c for c in stored_cars}
    plans: list[CarSyncChangePlan] = []

    for external_id, snapshot in gt7_by_external_id.items():
        stored = stored_by_external_id.get(external_id)

        if stored is None:
            kind = CarSyncChangeKind.CREATE
        elif stored.is_archived:
            # Back in GT7: restoring it also brings it up to date.
            kind = CarSyncChangeKind.RESTORE
        elif _differs(stored, snapshot):
            kind = CarSyncChangeKind.UPDATE
        else:
            continue

        plans.append(
            CarSyncChangePlan(
                kind=kind,
                car_id=stored.id if stored else None,
                external_id=external_id,
                snapshot=snapshot,
            )
        )

    for external_id, stored in stored_by_external_id.items():
        if external_id not in gt7_by_external_id and not stored.is_archived:
            plans.append(
                CarSyncChangePlan(
                    kind=CarSyncChangeKind.ARCHIVE,
                    car_id=stored.id,
                    external_id=external_id,
                    snapshot=None,
                )
            )

    return plans
