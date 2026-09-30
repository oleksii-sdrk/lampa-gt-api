import httpx
from pydantic import ValidationError

from app.jobs.exceptions import UpstreamError


async def get_upstream(
    client: httpx.AsyncClient, url: str, *, what: str
) -> httpx.Response:
    """GET `url`, turning transport failures and HTTP error statuses into an
    UpstreamError that says what was being fetched."""
    try:
        response = await client.get(url)
    except httpx.HTTPError as err:
        raise UpstreamError(
            f"Failed to fetch {what} ({url}): {type(err).__name__}: {err}"
        ) from err

    if response.is_error:
        raise UpstreamError(
            f"Failed to fetch {what} ({url}): "
            f"{response.status_code} {response.reason_phrase}"
        )

    return response


def summarize_validation_error(err: ValidationError, *, limit: int = 5) -> str:
    return "; ".join(
        f"{'.'.join(str(part) for part in error['loc']) or '(root)'}: {error['msg']}"
        for error in err.errors()[:limit]
    )
