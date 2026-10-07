import httpx
from pydantic import ValidationError

from app.core.exceptions import UpstreamError
from app.jobs.sync.listings.config import GT7_LISTINGS_DATA_URL
from app.jobs.sync.listings.schemas import RawListingsFeedDTO
from app.jobs.upstream import get_upstream, summarize_validation_error


async def fetch_listings_snapshot(
    *, url: str = GT7_LISTINGS_DATA_URL, client: httpx.AsyncClient
) -> RawListingsFeedDTO:
    response = await get_upstream(client, url, what="listings feed")

    try:
        payload = response.json()
    except ValueError as err:
        raise UpstreamError(
            f"Failed to parse listings feed JSON from {url}"
        ) from err

    try:
        return RawListingsFeedDTO.model_validate(payload)
    except ValidationError as err:
        raise UpstreamError(
            f"Listings feed schema validation failed: {summarize_validation_error(err)}"
        ) from err
