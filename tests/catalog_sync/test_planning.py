from typing import Any
from uuid import uuid4

from app.car_sync_changes.enums import CarSyncChangeKind
from app.catalog_sync.planning import (
    plan_car_changes,
    plan_manufacturer_changes,
)
from app.catalog_sync.schemas import StoredCarDTO, StoredManufacturerDTO
from app.gt7_catalog.schemas import Gt7CarDTO, Gt7ManufacturerDTO
from app.manufacturer_sync_changes.enums import ManufacturerSyncChangeKind
from app.manufacturers.enums import Country

SKYLINE: dict[str, Any] = {
    "external_id": 102,
    "manufacturer_external_id": 28,
    "model": "Skyline GTS-R (R31) '87",
    "pp": 440.85,
    "group": None,
    "is_vgt": False,
    "drivetrain": "FR",
    "aspiration": "TC (Turbocharger)",
    "displacement": 1998,
    "engines": 1,
    "hp_power": 210,
    "hp_power_rpm": 6500,
    "max_torque": 245.0,
    "max_torque_rpm": 5000,
    "weight": 1340,
    "length": 4660,
    "width": 1690,
    "height": 1365,
}


def gt7_car(**changes: Any) -> Gt7CarDTO:
    return Gt7CarDTO.model_validate({**SKYLINE, **changes})


def stored_car(*, is_archived: bool = False, **changes: Any) -> StoredCarDTO:
    data = {**SKYLINE, **changes}
    manufacturer_external_id = data.pop("manufacturer_external_id")

    return StoredCarDTO.model_validate(
        {
            **data,
            "id": uuid4(),
            "is_archived": is_archived,
            "manufacturer": {"external_id": manufacturer_external_id},
        }
    )


def kinds(plans) -> list:
    return [plan.kind for plan in plans]


def test_a_car_that_matches_needs_nothing():
    assert plan_car_changes([gt7_car()], [stored_car()]) == []


def test_a_car_unknown_to_the_database_is_created():
    (plan,) = plan_car_changes([gt7_car()], [])

    assert plan.kind == CarSyncChangeKind.CREATE
    assert plan.car_id is None
    assert plan.snapshot == gt7_car()


def test_a_car_that_differs_is_updated_with_the_whole_snapshot():
    stored = stored_car(pp=441.0)

    (plan,) = plan_car_changes([gt7_car()], [stored])

    assert plan.kind == CarSyncChangeKind.UPDATE
    assert plan.car_id == stored.id
    assert plan.snapshot == gt7_car()


def test_a_new_manufacturer_of_a_car_is_a_change():
    plans = plan_car_changes(
        [gt7_car(manufacturer_external_id=29)], [stored_car()]
    )

    assert kinds(plans) == [CarSyncChangeKind.UPDATE]


def test_a_car_gone_from_gt7_is_archived():
    stored = stored_car()

    (plan,) = plan_car_changes([], [stored])

    assert plan.kind == CarSyncChangeKind.ARCHIVE
    assert plan.car_id == stored.id
    assert plan.snapshot is None


def test_an_archived_car_back_in_gt7_is_restored_even_unchanged():
    plans = plan_car_changes([gt7_car()], [stored_car(is_archived=True)])

    assert kinds(plans) == [CarSyncChangeKind.RESTORE]


def test_an_archived_car_gone_from_gt7_needs_nothing():
    assert plan_car_changes([], [stored_car(is_archived=True)]) == []


def manufacturer(**changes: Any) -> Gt7ManufacturerDTO:
    return Gt7ManufacturerDTO.model_validate(
        {"external_id": 28, "brand": "Nissan", "country": "jp", **changes}
    )


def stored_manufacturer(**changes: Any) -> StoredManufacturerDTO:
    return StoredManufacturerDTO.model_validate(
        {
            "id": uuid4(),
            "external_id": 28,
            "brand": "Nissan",
            "country": "jp",
            **changes,
        }
    )


def test_a_manufacturer_that_matches_needs_nothing():
    assert (
        plan_manufacturer_changes([manufacturer()], [stored_manufacturer()])
        == []
    )


def test_a_manufacturer_unknown_to_the_database_is_created():
    (plan,) = plan_manufacturer_changes([manufacturer(country=None)], [])

    assert plan.kind == ManufacturerSyncChangeKind.CREATE
    assert plan.manufacturer_id is None
    assert plan.snapshot.country is None


def test_a_renamed_or_moved_manufacturer_is_updated():
    stored = stored_manufacturer()

    renamed = plan_manufacturer_changes(
        [manufacturer(brand="NISSAN")], [stored]
    )
    moved = plan_manufacturer_changes([manufacturer(country="us")], [stored])

    assert kinds(renamed) == [ManufacturerSyncChangeKind.UPDATE]
    assert kinds(moved) == [ManufacturerSyncChangeKind.UPDATE]
    assert moved[0].manufacturer_id == stored.id
    assert moved[0].snapshot.country == Country.US


def test_a_country_gt7_does_not_know_is_not_a_change():
    assert (
        plan_manufacturer_changes(
            [manufacturer(country=None)], [stored_manufacturer()]
        )
        == []
    )


def test_a_manufacturer_gone_from_gt7_needs_nothing():
    assert plan_manufacturer_changes([], [stored_manufacturer()]) == []
