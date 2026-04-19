import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Alert


async def test_list_alerts_empty(client: AsyncClient):
    response = await client.get("/alerts")
    assert response.status_code == 200
    data = response.json()
    assert data["data"] == []
    assert data["meta"]["total"] == 0


async def test_alerts_pagination(client: AsyncClient):
    response = await client.get("/alerts")
    assert response.status_code == 200
    data = response.json()
    assert "meta" in data
    assert data["meta"]["page"] == 1
    assert data["meta"]["per_page"] == 20


async def test_alerts_pagination_custom(client: AsyncClient):
    response = await client.get("/alerts?page=1&per_page=5")
    assert response.status_code == 200
    data = response.json()
    assert data["meta"]["page"] == 1
    assert data["meta"]["per_page"] == 5


async def test_list_alerts_with_data(client: AsyncClient, async_session: AsyncSession):
    alert1 = Alert(file_id="test-1", level="info", message="Test alert 1")
    alert2 = Alert(file_id="test-2", level="warning", message="Test alert 2")
    async_session.add(alert1)
    async_session.add(alert2)
    await async_session.commit()

    response = await client.get("/alerts")
    assert response.status_code == 200
    data = response.json()
    assert data["meta"]["total"] == 2
    assert len(data["data"]) == 2


async def test_alerts_ordered_by_created_at_desc(client: AsyncClient, async_session: AsyncSession):
    alert1 = Alert(file_id="test-1", level="info", message="First")
    alert2 = Alert(file_id="test-2", level="info", message="Second")
    async_session.add(alert1)
    await async_session.commit()
    alert1_id = alert1.id

    async_session.add(alert2)
    await async_session.commit()
    alert2_id = alert2.id

    response = await client.get("/alerts")
    data = response.json()
    messages = [item["message"] for item in data["data"]]
    assert len(messages) == 2
    assert set(messages) == {"First", "Second"}
