from app.core.exceptions import (
    ConflictError,
    ConstraintViolationError,
    NotFoundError,
)


class CarSyncChangeNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Car sync change")


class CarManufacturerNotApprovedError(ConflictError):
    def __init__(self):
        super().__init__(
            "The car's manufacturer is not approved yet",
            code="car_manufacturer_not_approved",
        )


class CarCreateNeedsOwnApprovalError(ConstraintViolationError):
    def __init__(self):
        super().__init__(
            "A new car is approved on its own, with its price",
            code="car_create_needs_own_approval",
        )
