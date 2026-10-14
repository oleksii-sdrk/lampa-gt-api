from pydantic import computed_field

from app.track_layouts.schemas import TrackLayoutPublicDTO
from app.tracks.schemas import TrackPublicDTO


class TrackViewDTO(TrackPublicDTO):
    layouts: list[TrackLayoutPublicDTO]

    @computed_field
    def is_empty(self) -> bool:
        return not self.layouts

    @computed_field
    def is_archived(self) -> bool:
        return bool(self.layouts) and all(
            layout.is_archived for layout in self.layouts
        )
