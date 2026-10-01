from typing import Annotated

from fastapi import Depends

from app.tracks.repository import TrackRepository
from app.tracks.service import TrackRepositoryABC, TrackService


def make_track_repository(
    repo: Annotated[TrackRepository, Depends()],
) -> TrackRepositoryABC:
    return repo


type TrackRepositoryDep = Annotated[
    TrackRepositoryABC,
    Depends(make_track_repository),
]


def make_track_service(repo: TrackRepositoryDep) -> TrackService:
    return TrackService(repo)


type TrackServiceDep = Annotated[
    TrackService,
    Depends(make_track_service),
]
