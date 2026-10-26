from typing import Any

import pytest

from app.cars.enums import Aspiration, CarGroup, DriveTrain
from app.core.exceptions import UpstreamError
from app.gt7_catalog.mapping import map_cars, map_manufacturers
from app.gt7_catalog.schemas import RawCarDTO, RawTunerDTO
from app.manufacturers.enums import Country

# Records as the ru chunk has them (only the fields the mapping reads).
SKYLINE: dict[str, Any] = {
    "id": "car102",
    "manufacturerId": "tnr28",
    "countryId": "carctry2",
    "nameShort": "Skyline GTS-R (R31) '87",
    "nameLong": "Nissan Skyline GTS-R (R31) '87",
    "carClass": "Гр. N",
    "performancePoint": "ТР 440.85",
    "driveTrain": "FR",
    "aspiration_v": 1,
    "maxPower": "210 л. с. / 6 500 об/мин",
    "maxTorque": "245,0 Н/м / 5 000 об/мин",
    "power_v": 210,
    "torque_v": 245,
    "displacement_v": "1998",
    "weight_v": 1340,
    "length_v": 4660,
    "width_v": 1690,
    "height_v": 1365,
}


def car(**changes: Any) -> RawCarDTO:
    return RawCarDTO.model_validate({**SKYLINE, **changes})


def map_one(raw: RawCarDTO):
    (mapped,) = map_cars({raw.id: raw})
    return mapped


def test_maps_a_road_car():
    mapped = map_one(car())

    assert mapped.model_dump() == {
        "external_id": 102,
        "manufacturer_external_id": 28,
        "model": "Skyline GTS-R (R31) '87",
        "pp": 440.85,
        "group": None,
        "is_vgt": False,
        "drivetrain": DriveTrain.FR,
        "aspiration": Aspiration.TC,
        "displacement": 1998,
        "engines": 1,
        "hp_power": 210,
        "hp_power_rpm": 6500,
        "max_torque": 245,
        "max_torque_rpm": 5000,
        "weight": 1340,
        "length": 4660,
        "width": 1690,
        "height": 1365,
    }


@pytest.mark.parametrize(
    ("car_class", "group"),
    [
        ("Гр. N", None),
        ("Гр. X", None),
        ("Гр. 1", CarGroup.GR_1),
        ("Гр. 3", CarGroup.GR_3),
        ("Гр. B", CarGroup.GR_B),
        ("Gr.4", CarGroup.GR_4),
    ],
)
def test_takes_the_group_from_the_class(car_class, group):
    assert map_one(car(carClass=car_class)).group == group


@pytest.mark.parametrize(
    ("name_short", "name_long", "is_vgt"),
    [
        ("Bugatti VGT (Gr.1)", "Bugatti Vision Gran Turismo (Gr.1)", True),
        ("Xiaomi Vision Gran Turismo", "Xiaomi Vision Gran Turismo", True),
        ("RX-VISION GT3 EVO '26", "MAZDA RX-VISION GT3 EVO '26", False),
    ],
)
def test_tells_vgt_cars_by_name(name_short, name_long, is_vgt):
    raw = car(nameShort=name_short, nameLong=name_long)

    assert map_one(raw).is_vgt is is_vgt


def test_unknown_values_become_none():
    mapped = map_one(
        car(
            maxPower="- л. с. / - об/мин",
            power_v=-1,
            maxTorque="- Н/м / - об/мин",
            torque_v=-1,
            displacement_v="-1",
            weight_v=-1,
            length_v=-1,
            width_v=-1,
            height_v=-1,
            driveTrain="---",
            aspiration_v=5,
        )
    )

    assert mapped.hp_power is None
    assert mapped.hp_power_rpm is None
    assert mapped.max_torque is None
    assert mapped.max_torque_rpm is None
    assert mapped.displacement is None
    assert mapped.engines == 1
    assert mapped.weight is None
    assert mapped.length is None
    assert mapped.width is None
    assert mapped.height is None
    assert mapped.drivetrain is None
    assert mapped.aspiration is None


def test_a_value_may_lack_its_rpm():
    mapped = map_one(car(maxPower="416 л. с. / - об/мин", power_v=416))

    assert mapped.hp_power == 416
    assert mapped.hp_power_rpm is None


def test_splits_the_displacement_of_several_engines():
    mapped = map_one(car(displacement_v="654x4"))

    assert (mapped.displacement, mapped.engines) == (654, 4)


def test_takes_whole_numbers_written_as_floats():
    # The chunk writes 1000 as 1e3.
    assert map_one(car(weight_v=1000.0)).weight == 1000


@pytest.mark.parametrize(
    "changes",
    [
        {"carClass": "Гр. Z"},
        {"aspiration_v": 9},
        {"driveTrain": "6WD"},
        {"displacement_v": "1.998"},
        {"weight_v": 1340.5},
        {"id": "x102"},
    ],
)
def test_rejects_what_it_does_not_understand(changes):
    with pytest.raises(UpstreamError):
        map_one(car(**changes))


def test_takes_the_country_of_the_manufacturers_cars():
    tuners = {
        "tnr28": RawTunerDTO(id="tnr28", name="Nissan"),
        "tnr119": RawTunerDTO(id="tnr119", name="Tesla "),
        "tnr33": RawTunerDTO(id="tnr33", name="Gran Turismo"),
    }
    cars = {
        "car102": car(),
        "car3000": car(
            id="car3000", manufacturerId="tnr119", countryId="carctry3"
        ),
        "car2000": car(
            id="car2000", manufacturerId="tnr33", countryId="carctry0"
        ),
    }

    mapped = {m.external_id: m for m in map_manufacturers(tuners, cars)}

    assert (mapped[28].brand, mapped[28].country) == ("Nissan", Country.JP)
    assert (mapped[119].brand, mapped[119].country) == ("Tesla", Country.US)
    assert mapped[33].country is None


def test_a_manufacturer_without_cars_has_no_country():
    tuners = {"tnr28": RawTunerDTO(id="tnr28", name="Nissan")}

    (mapped,) = map_manufacturers(tuners, {})

    assert mapped.country is None


def test_rejects_an_unknown_country():
    tuners = {"tnr28": RawTunerDTO(id="tnr28", name="Nissan")}

    with pytest.raises(UpstreamError):
        map_manufacturers(tuners, {"car102": car(countryId="carctry99")})
