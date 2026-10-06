import hmac
from typing import Annotated

from fastapi import Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings
from app.core.exceptions import UnauthenticatedError

cron_bearer_scheme = HTTPBearer(auto_error=False)

type CronCredentialsDep = Annotated[
    HTTPAuthorizationCredentials | None,
    Security(cron_bearer_scheme),
]


async def get_cron_secret(credentials: CronCredentialsDep) -> None:
    # Compare as bytes: hmac.compare_digest raises TypeError on non-ASCII str,
    # which would turn a garbage Authorization header into a 500.
    if credentials is None or not hmac.compare_digest(
        credentials.credentials.encode(), settings.cron_secret.encode()
    ):
        raise UnauthenticatedError()
