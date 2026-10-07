from app.core.exceptions import ConflictError


class JobAlreadyRunningError(ConflictError):
    def __init__(self) -> None:
        super().__init__(
            "Sync is already in progress", code="job_already_running"
        )
