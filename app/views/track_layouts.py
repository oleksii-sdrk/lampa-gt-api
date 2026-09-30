from app.track_layouts.schemas import TrackLayoutPublicDTO
from app.tracks.schemas import TrackPublicDTO


class TrackLayoutViewDTO(TrackLayoutPublicDTO):
    track: TrackPublicDTO
