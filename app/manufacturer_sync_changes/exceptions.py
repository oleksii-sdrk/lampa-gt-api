from app.core.exceptions import ConstraintViolationError, NotFoundError


class ManufacturerSyncChangeNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Manufacturer sync change")


class ManufacturerCountryRequiredError(ConstraintViolationError):
    def __init__(self):
        super().__init__(
            "GT7 has no country for this manufacturer: give one",
            code="manufacturer_country_required",
            fields=("country",),
        )
