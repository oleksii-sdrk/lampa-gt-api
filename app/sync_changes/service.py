from app.sync_changes.repository import SyncChangeRepository
from app.sync_changes.schemas import SyncSummaryDTO


class SyncChangeService:
    def __init__(self, repo: SyncChangeRepository):
        self._repo = repo

    async def get_summary(self) -> SyncSummaryDTO:
        return await self._repo.get_summary()
