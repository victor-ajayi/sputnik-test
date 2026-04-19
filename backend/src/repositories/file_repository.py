from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import StoredFile


class FileRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_paginated(
        self, page: int = 1, per_page: int = 20
    ) -> tuple[list[StoredFile], int]:
        offset = (page - 1) * per_page

        count_result = await self._session.execute(select(func.count()).select_from(StoredFile))
        total = count_result.scalar() or 0

        result = await self._session.execute(
            select(StoredFile).order_by(StoredFile.created_at.desc()).offset(offset).limit(per_page)
        )
        items = list(result.scalars().all())

        return items, total

    async def get_by_id(self, file_id: str) -> StoredFile | None:
        return await self._session.get(StoredFile, file_id)

    async def add(self, file_item: StoredFile) -> StoredFile:
        self._session.add(file_item)
        await self._session.commit()
        await self._session.refresh(file_item)
        return file_item

    async def update(self, file_item: StoredFile) -> StoredFile:
        await self._session.commit()
        await self._session.refresh(file_item)
        return file_item

    async def delete(self, file_id: str) -> bool:
        file_item = await self.get_by_id(file_id)
        if not file_item:
            return False
        await self._session.delete(file_item)
        await self._session.commit()
        return True
