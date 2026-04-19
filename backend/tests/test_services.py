import pytest
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock

from sqlalchemy.ext.asyncio import AsyncSession

from src.services.file_service import FileService, sanitize_filename, safe_path_join
from src.models import StoredFile, Alert


class TestSanitizeFilename:
    def test_sanitize_removes_special_chars(self):
        result = sanitize_filename("file<>:*/?.png")
        assert "<" not in result
        assert ">" not in result
        assert ":" not in result

    def test_sanitize_truncates_long_names(self):
        long_name = "a" * 300 + ".png"
        result = sanitize_filename(long_name)
        assert len(result) <= 255

    def test_sanitize_preserves_extension(self):
        result = sanitize_filename("my-file.PDF")
        assert ".PDF" in result or ".pdf" in result.lower()


class TestSafePathJoin:
    def test_safe_path_join_normal(self):
        base = Path("/storage")
        result = safe_path_join(base, "file.png")
        assert str(result) == "/storage/file.png"

    def test_safe_path_join_traversal_attack(self):
        base = Path("/storage/files")
        with pytest.raises(ValueError, match="traversal"):
            safe_path_join(base, "../../etc/passwd")


async def test_file_service_create_file(async_session: AsyncSession):
    service = FileService(async_session)

    file_content = b"\x89PNG\r\n\x1a\nfake png"
    upload_file = MagicMock()
    upload_file.filename = "test.png"
    upload_file.content_type = "image/png"
    upload_file.read = AsyncMock(return_value=file_content)

    with patch("src.services.file_service.process_file_async"):
        result = await service.create_file(title="Test", upload_file=upload_file)

    assert result.title == "Test"
    assert result.mime_type == "image/png"
    assert result.original_name == "test.png"
    assert result.processing_status == "uploaded"


async def test_file_service_create_file_empty(async_session: AsyncSession):
    service = FileService(async_session)

    upload_file = MagicMock()
    upload_file.filename = "empty.txt"
    upload_file.content_type = "text/plain"
    upload_file.read = AsyncMock(return_value=b"")

    with pytest.raises(Exception, match="empty"):
        await service.create_file(title="Empty", upload_file=upload_file)


async def test_file_service_get_file(async_session: AsyncSession):
    service = FileService(async_session)

    file = StoredFile(
        id="get-svc-test",
        title="Service Test",
        original_name="test.png",
        stored_name="get-svc-test.png",
        mime_type="image/png",
        size=100,
        processing_status="uploaded",
    )
    async_session.add(file)
    await async_session.commit()

    result = await service.get_file("get-svc-test")
    assert result.title == "Service Test"


async def test_file_service_get_file_not_found(async_session: AsyncSession):
    service = FileService(async_session)

    with pytest.raises(Exception, match="not found"):
        await service.get_file("nonexistent")


async def test_file_service_update_file(async_session: AsyncSession):
    service = FileService(async_session)

    file = StoredFile(
        id="update-svc-test",
        title="Original",
        original_name="test.png",
        stored_name="update-svc-test.png",
        mime_type="image/png",
        size=100,
        processing_status="uploaded",
    )
    async_session.add(file)
    await async_session.commit()

    result = await service.update_file("update-svc-test", "Updated Title")
    assert result.title == "Updated Title"


async def test_file_service_delete_file(async_session: AsyncSession):
    service = FileService(async_session)

    file = StoredFile(
        id="delete-svc-test",
        title="To Delete",
        original_name="test.png",
        stored_name="delete-svc-test.png",
        mime_type="image/png",
        size=100,
        processing_status="uploaded",
    )
    async_session.add(file)
    await async_session.commit()

    await service.delete_file("delete-svc-test")

    with pytest.raises(Exception, match="not found"):
        await service.get_file("delete-svc-test")


async def test_file_service_list_paginated(async_session: AsyncSession):
    service = FileService(async_session)

    for i in range(10):
        file = StoredFile(
            id=f"svc-page-{i}",
            title=f"File {i}",
            original_name=f"file{i}.png",
            stored_name=f"svc-page-{i}.png",
            mime_type="image/png",
            size=100,
            processing_status="uploaded",
        )
        async_session.add(file)
    await async_session.commit()

    items, total = await service.list_files_paginated(page=1, per_page=5)
    assert len(items) == 5
    assert total == 10


async def test_alert_service_list_paginated(async_session: AsyncSession):
    from src.services.alert_service import AlertService

    service = AlertService(async_session)

    for i in range(8):
        alert = Alert(file_id=f"file-{i}", level="info", message=f"Alert {i}")
        async_session.add(alert)
    await async_session.commit()

    items, total = await service.list_alerts_paginated(page=1, per_page=3)
    assert len(items) == 3
    assert total == 8


async def test_alert_service_create_alert(async_session: AsyncSession):
    from src.services.alert_service import AlertService

    service = AlertService(async_session)

    result = await service.create_alert(
        file_id="test-file",
        level="warning",
        message="Test warning",
    )

    assert result.file_id == "test-file"
    assert result.level == "warning"
    assert result.message == "Test warning"
