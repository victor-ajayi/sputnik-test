from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Alert


class AlertRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_paginated(self, page: int = 1, per_page: int = 20) -> tuple[list[Alert], int]:
        offset = (page - 1) * per_page

        count_result = await self._session.execute(select(func.count()).select_from(Alert))
        total = count_result.scalar() or 0

        result = await self._session.execute(
            select(Alert).order_by(Alert.created_at.desc()).offset(offset).limit(per_page)
        )
        items = list(result.scalars().all())

        return items, total

    async def list_by_file_id(self, file_id: str) -> list[Alert]:
        result = await self._session.execute(
            select(Alert).where(Alert.file_id == file_id).order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())

    async def add(self, alert: Alert) -> Alert:
        self._session.add(alert)
        await self._session.commit()
        await self._session.refresh(alert)
        return alert

    async def delete_by_file_id(self, file_id: str) -> int:
        result = await self._session.execute(delete(Alert).where(Alert.file_id == file_id))
        await self._session.commit()
        return result.rowcount
