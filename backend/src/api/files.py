from fastapi import APIRouter, Depends, Form, Query, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.database import get_db
from src.schemas import FileItem, FileUpdate, PaginationMeta, PaginatedResponse
from src.services import FileService

router = APIRouter(prefix="/files", tags=["files"])
settings = get_settings()


async def get_file_service(session: AsyncSession = Depends(get_db)) -> FileService:
    return FileService(session)


@router.get("", response_model=PaginatedResponse[FileItem])
async def list_files(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    service: FileService = Depends(get_file_service),
):
    items, total = await service.list_files_paginated(page, per_page)
    total_pages = (total + per_page - 1) // per_page if total > 0 else 1

    return PaginatedResponse(
        data=items,
        meta=PaginationMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.post("", response_model=FileItem, status_code=status.HTTP_201_CREATED)
async def create_file(
    title: str = Form(...),
    file: UploadFile = File(...),
    service: FileService = Depends(get_file_service),
):
    return await service.create_file(title=title, upload_file=file)


@router.get("/{file_id}", response_model=FileItem)
async def get_file(
    file_id: str,
    service: FileService = Depends(get_file_service),
):
    return await service.get_file(file_id)


@router.patch("/{file_id}", response_model=FileItem)
async def update_file(
    file_id: str,
    payload: FileUpdate,
    service: FileService = Depends(get_file_service),
):
    return await service.update_file(file_id=file_id, title=payload.title)


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(
    file_id: str,
    service: FileService = Depends(get_file_service),
):
    await service.delete_file(file_id)
