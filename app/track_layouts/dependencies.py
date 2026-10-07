from typing import Annotated

from fastapi import Depends

from app.track_layouts.repository import TrackLayoutRepository
from app.track_layouts.service import (
    TrackLayoutRepositoryABC,
    TrackLayoutService,
)


def make_track_layout_repository(
    repo: Annotated[TrackLayoutRepository, Depends()],
) -> TrackLayoutRepositoryABC:
    return repo


type TrackLayoutRepositoryDep = Annotated[
    TrackLayoutRepositoryABC,
    Depends(make_track_layout_repository),
]


def make_track_layout_service(
    repo: TrackLayoutRepositoryDep,
) -> TrackLayoutService:
    return TrackLayoutService(repo)


type TrackLayoutServiceDep = Annotated[
    TrackLayoutService,
    Depends(make_track_layout_service),
]
