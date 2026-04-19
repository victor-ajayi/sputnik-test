from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Alert
from src.repositories import AlertRepository


class AlertService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._alert_repo = AlertRepository(session)

    async def list_alerts_paginated(
        self, page: int = 1, per_page: int = 20
    ) -> tuple[list[Alert], int]:
        return await self._alert_repo.list_paginated(page, per_page)

    async def create_alert(self, file_id: str, level: str, message: str) -> Alert:
        alert = Alert(file_id=file_id, level=level, message=message)
        return await self._alert_repo.add(alert)
