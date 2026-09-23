import httpx
from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.core.exceptions import UnauthorizedError
from app.core.schemas.base import BaseDTO

# Local-dev-only helper: signs in against Supabase Auth directly so you
# can paste a real access token into Swagger's "Authorize" dialog
# without leaving /docs or reaching for curl. Never mounted unless
# settings.debug is set (see app/main.py) -- this must never exist in
# production, since it's effectively a raw password-grant proxy.
dev_router = APIRouter(prefix="/dev", tags=["Dev"])


class DevAuthTokensRequestDTO(BaseDTO):
    email: str
    password: str


class DevAuthTokensResponseDTO(BaseDTO):
    access_token: str
    refresh_token: str


@dev_router.post("/tokens", status_code=status.HTTP_200_OK)
async def get_dev_auth_tokens(
    payload: DevAuthTokensRequestDTO,
) -> DevAuthTokensResponseDTO:
    if not settings.supabase_publishable_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="SUPABASE_PUBLISHABLE_KEY is not configured",
        )

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.supabase_url}/auth/v1/token",
            params={"grant_type": "password"},
            headers={"apikey": settings.supabase_publishable_key},
            json={"email": payload.email, "password": payload.password},
        )

    if response.is_error:
        raise UnauthorizedError(
            detail=response.json().get(
                "error_description",
                "Invalid credentials",
            )
        )

    return DevAuthTokensResponseDTO.model_validate(response.json())
