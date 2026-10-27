from collections.abc import Callable
from dataclasses import dataclass

from app.cars.exceptions import CarNotFoundError
from app.cars.model import Car
from app.core.exceptions import NotFoundError
from app.core.storage.buckets import AVATARS_BUCKET, CATALOG_BUCKET
from app.manufacturers.exceptions import ManufacturerNotFoundError
from app.manufacturers.model import Manufacturer
from app.track_layouts.exceptions import TrackLayoutNotFoundError
from app.track_layouts.model import TrackLayout
from app.tracks.exceptions import TrackNotFoundError
from app.tracks.model import Track
from app.user_profiles.exceptions import UserProfileNotFoundError
from app.user_profiles.model import UserProfile

# What has an image of its own in a bucket.
type ImageEntity = Car | Manufacturer | Track | TrackLayout | UserProfile


@dataclass(frozen=True)
class ImageKind[T: ImageEntity]:
    """Where a bucket keeps an entity's image and which column says it is
    there. The path is fixed by the entity; the extension only names the
    file, its content type is whatever was uploaded."""

    model: type[T]
    bucket: str
    path: Callable[[T], str]
    flag: str
    not_found: Callable[[], NotFoundError]


CAR_IMAGE = ImageKind(
    Car,
    CATALOG_BUCKET,
    lambda car: f"cars/{car.external_id}.png",
    "has_image",
    CarNotFoundError,
)
MANUFACTURER_LOGO = ImageKind(
    Manufacturer,
    CATALOG_BUCKET,
    lambda manufacturer: f"manufacturers/{manufacturer.external_id}.png",
    "has_logo",
    ManufacturerNotFoundError,
)
TRACK_LOGO = ImageKind(
    Track,
    CATALOG_BUCKET,
    lambda track: f"tracks/{track.external_id}.png",
    "has_logo",
    TrackNotFoundError,
)
TRACK_LAYOUT_IMAGE = ImageKind(
    TrackLayout,
    CATALOG_BUCKET,
    lambda layout: f"track_layouts/{layout.external_id}.jpg",
    "has_image",
    TrackLayoutNotFoundError,
)
USER_AVATAR = ImageKind(
    UserProfile,
    AVATARS_BUCKET,
    lambda profile: f"{profile.user_id}.png",
    "has_avatar",
    UserProfileNotFoundError,
)
