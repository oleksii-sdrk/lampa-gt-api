from typing import Sequence

from app.jobs.exceptions import UpstreamError


class UnknownManufacturerExternalIdsError(UpstreamError):
    def __init__(self, external_ids: Sequence[int]):
        ids = ", ".join(str(i) for i in external_ids)
        super().__init__(f"Unknown manufacturer external_id(s) in catalog: {ids}")
