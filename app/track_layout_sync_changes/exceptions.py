from app.core.exceptions import (
    ConflictError,
    ConstraintViolationError,
    NotFoundError,
)


class TrackLayoutSyncChangeNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Track layout sync change")


class TrackLayoutTrackNotApprovedError(ConflictError):
    def __init__(self):
        super().__init__(
            "The layout's track is not approved yet",
            code="track_layout_track_not_approved",
        )


class TrackLayoutCreateNeedsOwnApprovalError(ConstraintViolationError):
    def __init__(self):
        super().__init__(
            "A new layout is approved on its own, with what GT7 does not have",
            code="track_layout_create_needs_own_approval",
        )
