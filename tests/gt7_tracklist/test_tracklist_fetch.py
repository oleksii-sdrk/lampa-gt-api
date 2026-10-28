import pytest

from app.core.exceptions import UpstreamError
from app.gt7_tracklist.config import GT7_TRACKLIST_ASSETS_URL
from app.gt7_tracklist.fetch import (
    find_logo_chunk_urls,
    resolve_tracks_chunk_url,
)

INDEX_JS = (
    '"./tracks.gb-Bhx4zm8c.js","./tracks.ru-DTDv41fW.js",'
    '"./tracks-id-list.ru-DygARI60.js",'
    '"../../../generated-assets_tracks/images/track_logos/light/30cb0b.png"'
    ":()=>B(()=>import(`./30cb0b-B4OztsW5.js`),[]),"
    '"../../../generated-assets_tracks/images/track_logos/light/39f155.png"'
    ":()=>B(()=>import(`./39f155-Dg_fFdVS.js`),[])"
)


def test_finds_the_tracks_chunk_of_a_locale():
    assert resolve_tracks_chunk_url(INDEX_JS, "ru") == (
        f"{GT7_TRACKLIST_ASSETS_URL}/tracks.ru-DTDv41fW.js"
    )
    assert resolve_tracks_chunk_url(INDEX_JS, "gb") == (
        f"{GT7_TRACKLIST_ASSETS_URL}/tracks.gb-Bhx4zm8c.js"
    )


def test_fails_when_the_bundle_does_not_name_the_chunk():
    with pytest.raises(UpstreamError):
        resolve_tracks_chunk_url(INDEX_JS, "de")


def test_finds_the_logo_chunk_of_every_track():
    assert find_logo_chunk_urls(INDEX_JS) == {
        "30cb0b": f"{GT7_TRACKLIST_ASSETS_URL}/30cb0b-B4OztsW5.js",
        "39f155": f"{GT7_TRACKLIST_ASSETS_URL}/39f155-Dg_fFdVS.js",
    }
