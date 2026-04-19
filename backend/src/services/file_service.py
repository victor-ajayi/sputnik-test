import logging
import re
from pathlib import Path
from uuid import uuid4

import filetype

from src.tasks import process_file_async
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.models import StoredFile
from src.repositories import FileRepository, AlertRepository
from src.utils import safe_path_join

logger = logging.getLogger(__name__)
settings = get_settings()

STORAGE_DIR = settings.STORAGE_DIR
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def sanitize_filename(filename: str) -> str:
    safe_name = re.sub(r"[^\w\-.]", "_", filename)
    safe_name = re.sub(r"\.+", ".", safe_name)
    return safe_name[:255]


class FileService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._file_repo = FileRepository(session)
        self._alert_repo = AlertRepository(session)

    async def list_files_paginated(
        self, page: int = 1, per_page: int = 20
    ) -> tuple[list[StoredFile], int]:
        return await self._file_repo.list_paginated(page, per_page)

    async def get_file(self, file_id: str) -> StoredFile:
        file_item = await self._file_repo.get_by_id(file_id)
        if not file_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
        return file_item

    async def create_file(self, title: str, upload_file: UploadFile) -> StoredFile:
        content = await upload_file.read()
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File is empty")

        file_size = len(content)
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE} bytes",
            )

        kind = filetype.guess(content)
        mime_type = kind.mime if kind else "application/octet-stream"

        if mime_type not in settings.ALLOWED_FILE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type '{mime_type}' not allowed",
            )

        original_name = sanitize_filename(upload_file.filename or "unnamed")
        file_id = str(uuid4())
        safe_suffix = Path(original_name).suffix.lower()
        stored_name = f"{file_id}{safe_suffix}"

        stored_path = safe_path_join(STORAGE_DIR, stored_name)
        stored_path.write_bytes(content)

        file_item = StoredFile(
            id=file_id,
            title=title,
            original_name=original_name,
            stored_name=stored_name,
            mime_type=mime_type,
            size=file_size,
            processing_status="uploaded",
        )

        file_item = await self._file_repo.add(file_item)
        process_file_async.delay(file_item.id)
        return file_item

    async def update_file(self, file_id: str, title: str) -> StoredFile:
        file_item = await self._file_repo.get_by_id(file_id)
        if not file_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
        file_item.title = title
        return await self._file_repo.update(file_item)

    async def delete_file(self, file_id: str) -> None:
        file_item = await self._file_repo.get_by_id(file_id)
        if not file_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

        stored_path = safe_path_join(STORAGE_DIR, file_item.stored_name)
        if stored_path.exists():
            stored_path.unlink()
            logger.info(f"Deleted file from storage: {stored_path}")

        await self._alert_repo.delete_by_file_id(file_id)
        await self._file_repo.delete(file_id)
        logger.info(f"Deleted file record and related alerts: {file_id}")

    async def get_file_path(self, file_id: str) -> tuple[StoredFile, Path]:
        file_item = await self.get_file(file_id)
        stored_path = safe_path_join(STORAGE_DIR, file_item.stored_name)
        if not stored_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stored file not found"
            )
        return file_item, stored_path
