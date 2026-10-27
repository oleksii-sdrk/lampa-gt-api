from app.cars.enums import CarCategory, CarGroup

# Values a car does not store but derives from its GT7 fields, shared by the
# stored car and a staged change of one.


# GT7 knows a car's class and whether it is a VGT; the category follows from
# them.
def car_category(group: CarGroup | None, is_vgt: bool) -> CarCategory:
    if is_vgt:
        return CarCategory.VGT

    return CarCategory.ROAD if group is None else CarCategory.GROUP


def car_details_url(external_id: int) -> str:
    return f"https://www.gran-turismo.com/gb/gt7/carlist/id/car{external_id}"


# GT7's own image of a car, for a car GT7 has and the bucket may not yet.
def gt7_car_thumbnail_url(external_id: int) -> str:
    return f"https://www.gran-turismo.com/common/dist/gt7/carlist/car_thumbnails/car{external_id}.png"
