import pytest

from app.core.exceptions import UpstreamError
from app.gt7_catalog.config import GT7_CARLIST_ASSETS_URL
from app.gt7_catalog.fetch import resolve_chunk_url

INDEX_JS = (
    '"./cars-id-list.ru-Cn7aNZ2Y.js","./cars.gb-qv61pkgw.js",'
    '"./cars.ru-BFLbnDh3.js","./tuners.ru-zrIjzZI5.js"'
)


def test_finds_the_chunk_of_the_catalog_locale():
    assert resolve_chunk_url(INDEX_JS, "cars") == (
        f"{GT7_CARLIST_ASSETS_URL}/cars.ru-BFLbnDh3.js"
    )
    assert resolve_chunk_url(INDEX_JS, "tuners") == (
        f"{GT7_CARLIST_ASSETS_URL}/tuners.ru-zrIjzZI5.js"
    )


def test_fails_when_the_bundle_does_not_name_the_chunk():
    with pytest.raises(UpstreamError):
        resolve_chunk_url(INDEX_JS, "countries")
