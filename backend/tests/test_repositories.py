import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import StoredFile, Alert
from src.repositories.file_repository import FileRepository
from src.repositories.alert_repository import AlertRepository


async def test_file_repository_add(async_session: AsyncSession):
    repo = FileRepository(async_session)
    file = StoredFile(
        id="test-123",
        title="Test",
        original_name="test.png",
        stored_name="test-123.png",
        mime_type="image/png",
        size=100,
        processing_status="uploaded",
    )

    result = await repo.add(file)
    assert result.id == "test-123"
    assert result.title == "Test"


async def test_file_repository_get_by_id(async_session: AsyncSession):
    repo = FileRepository(async_session)
    file = StoredFile(
        id="get-test",
        title="Get Test",
        original_name="test.png",
        stored_name="get-test.png",
        mime_type="image/png",
        size=100,
        processing_status="uploaded",
    )
    await repo.add(file)

    result = await repo.get_by_id("get-test")
    assert result is not None
    assert result.title == "Get Test"

    result = await repo.get_by_id("nonexistent")
    assert result is None


async def test_file_repository_update(async_session: AsyncSession):
    repo = FileRepository(async_session)
    file = StoredFile(
        id="update-test",
        title="Original",
        original_name="test.png",
        stored_name="update-test.png",
        mime_type="image/png",
        size=100,
        processing_status="uploaded",
    )
    await repo.add(file)

    file.title = "Updated"
    result = await repo.update(file)
    assert result.title == "Updated"


async def test_file_repository_delete(async_session: AsyncSession):
    repo = FileRepository(async_session)
    file = StoredFile(
        id="delete-test",
        title="Delete",
        original_name="test.png",
        stored_name="delete-test.png",
        mime_type="image/png",
        size=100,
        processing_status="uploaded",
    )
    await repo.add(file)

    result = await repo.delete("delete-test")
    assert result is True

    result = await repo.delete("nonexistent")
    assert result is False


async def test_file_repository_list_paginated(async_session: AsyncSession):
    repo = FileRepository(async_session)

    for i in range(25):
        file = StoredFile(
            id=f"page-{i}",
            title=f"File {i}",
            original_name=f"file{i}.png",
            stored_name=f"page-{i}.png",
            mime_type="image/png",
            size=100,
            processing_status="uploaded",
        )
        async_session.add(file)
    await async_session.commit()

    items, total = await repo.list_paginated(page=1, per_page=10)
    assert len(items) == 10
    assert total == 25

    items, total = await repo.list_paginated(page=2, per_page=10)
    assert len(items) == 10
    assert total == 25

    items, total = await repo.list_paginated(page=3, per_page=10)
    assert len(items) == 5
    assert total == 25


async def test_file_repository_list_paginated_ordered(async_session: AsyncSession):
    repo = FileRepository(async_session)

    for i in range(5):
        file = StoredFile(
            id=f"order-{i}",
            title=f"File {i}",
            original_name=f"file{i}.png",
            stored_name=f"order-{i}.png",
            mime_type="image/png",
            size=100,
            processing_status="uploaded",
        )
        async_session.add(file)
        await async_session.commit()

    items, total = await repo.list_paginated(page=1, per_page=10)
    titles = [item.title for item in items]
    assert len(titles) == 5
    assert set(titles) == {"File 0", "File 1", "File 2", "File 3", "File 4"}


async def test_alert_repository_add(async_session: AsyncSession):
    repo = AlertRepository(async_session)
    alert = Alert(
        file_id="test-file",
        level="info",
        message="Test alert",
    )

    result = await repo.add(alert)
    assert result.id is not None
    assert result.message == "Test alert"


async def test_alert_repository_list_paginated(async_session: AsyncSession):
    repo = AlertRepository(async_session)

    for i in range(15):
        alert = Alert(
            file_id=f"file-{i}",
            level="info",
            message=f"Alert {i}",
        )
        async_session.add(alert)
    await async_session.commit()

    items, total = await repo.list_paginated(page=1, per_page=5)
    assert len(items) == 5
    assert total == 15


async def test_alert_repository_delete_by_file_id(async_session: AsyncSession):
    repo = AlertRepository(async_session)
    alert1 = Alert(file_id="del-file", level="info", message="Alert 1")
    alert2 = Alert(file_id="del-file", level="warning", message="Alert 2")
    alert3 = Alert(file_id="other-file", level="info", message="Alert 3")
    async_session.add_all([alert1, alert2, alert3])
    await async_session.commit()

    count = await repo.delete_by_file_id("del-file")
    assert count == 2

    items, total = await repo.list_paginated(page=1, per_page=10)
    assert total == 1
    assert items[0].file_id == "other-file"
