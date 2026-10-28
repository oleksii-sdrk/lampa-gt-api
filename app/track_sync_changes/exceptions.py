from app.core.exceptions import ConstraintViolationError, NotFoundError


class TrackSyncChangeNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Track sync change")


class TrackCountryRequiredError(ConstraintViolationError):
    def __init__(self):
        super().__init__(
            "GT7 has no known country for this track: give one",
            code="track_country_required",
            fields=("country",),
        )
