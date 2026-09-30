from fastapi import status

from app.core.exceptions import AppError


class JobAlreadyRunningError(AppError):
    status_code = status.HTTP_409_CONFLICT

    def __init__(self):
        super().__init__("Sync is already in progress")


class UpstreamError(AppError):
    """The external source (GT7 site / listings feed) was unreachable or
    returned something we can't use -- not a client mistake and not a bug in
    this app, hence 502."""

    status_code = status.HTTP_502_BAD_GATEWAY
