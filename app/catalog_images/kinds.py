from collections.abc import Callable
from dataclasses import dataclass

from app.cars.exceptions import CarNotFoundError
from app.cars.model import Car
from app.core.exceptions import NotFoundError
from app.manufacturers.exceptions import ManufacturerNotFoundError
from app.manufacturers.model import Manufacturer
from app.track_layouts.exceptions import TrackLayoutNotFoundError
from app.track_layouts.model import TrackLayout
from app.tracks.exceptions import TrackNotFoundError
from app.tracks.model import Track

# What has an image of its own in the bucket.
type CatalogEntity = Car | Manufacturer | Track | TrackLayout


@dataclass(frozen=True)
class CatalogImageKind:
    """Where the bucket keeps an entity's image and which column says it is
    there. The path is fixed by the GT7 id; the extension only names the
    file, its content type is whatever was uploaded."""

    model: type[CatalogEntity]
    folder: str
    extension: str
    flag: str
    not_found: Callable[[], NotFoundError]

    def path(self, row: CatalogEntity) -> str:
        return f"{self.folder}/{row.external_id}.{self.extension}"


CAR_IMAGE = CatalogImageKind(Car, "cars", "png", "has_image", CarNotFoundError)
MANUFACTURER_LOGO = CatalogImageKind(
    Manufacturer, "manufacturers", "png", "has_logo", ManufacturerNotFoundError
)
TRACK_LOGO = CatalogImageKind(
    Track, "tracks", "png", "has_logo", TrackNotFoundError
)
TRACK_LAYOUT_IMAGE = CatalogImageKind(
    TrackLayout, "track_layouts", "jpg", "has_image", TrackLayoutNotFoundError
)
