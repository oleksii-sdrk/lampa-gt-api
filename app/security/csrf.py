import secrets
from typing import Annotated

from fastapi import HTTPException, Request, Response, Security, status
from fastapi.security import APIKeyHeader

from app.core.config import settings

CSRF_COOKIE_NAME = "csrf_token"
CSRF_HEADER_NAME = "X-CSRF-Token"

csrf_header_scheme = APIKeyHeader(
    name=CSRF_HEADER_NAME,
    scheme_name="CSRF Token",
    description="CSRF token can be found in cookies after GET /auth/csrf",
    auto_error=False,
)


def ensure_csrf_cookie(request: Request, response: Response) -> None:
    csrf_cookie = request.cookies.get(CSRF_COOKIE_NAME)

    if csrf_cookie is None:
        response.set_cookie(
            CSRF_COOKIE_NAME,
            secrets.token_urlsafe(32),
            httponly=False,
            secure=settings.cookie_secure,
            samesite="lax",
            max_age=settings.csrf_token_ttl_seconds,
            path="/",
        )


def verify_csrf(
    request: Request,
    csrf_header: Annotated[str | None, Security(csrf_header_scheme)],
) -> None:
    csrf_cookie = request.cookies.get(CSRF_COOKIE_NAME)

    if (
        csrf_cookie is None
        or csrf_header is None
        or not secrets.compare_digest(csrf_cookie, csrf_header)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF token is missing or invalid",
        )
