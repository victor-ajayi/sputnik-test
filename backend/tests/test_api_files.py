import io
from unittest.mock import patch

from httpx import AsyncClient


async def test_list_files_empty(client: AsyncClient):
    response = await client.get("/files")
    assert response.status_code == 200
    data = response.json()
    assert data["data"] == []
    assert data["meta"]["total"] == 0
    assert data["meta"]["page"] == 1


async def test_create_file(client: AsyncClient):
    file_content = b"\x89PNG\r\n\x1a\nfake png content"
    files = {"file": ("test.png", io.BytesIO(file_content), "image/png")}
    data = {"title": "Test File"}

    with patch("src.services.file_service.process_file_async.delay"):
        response = await client.post("/files", data=data, files=files)

    assert response.status_code == 201
    result = response.json()
    assert result["title"] == "Test File"
    assert result["mime_type"] == "image/png"
    assert result["processing_status"] == "uploaded"
    assert "id" in result


async def test_create_file_wrong_type(client: AsyncClient):
    file_content = b"#!/bin/bash\necho 'hello'"
    files = {"file": ("script.sh", io.BytesIO(file_content), "application/x-sh")}
    data = {"title": "Script"}

    response = await client.post("/files", data=data, files=files)
    assert response.status_code == 400
    assert "not allowed" in response.json()["detail"]


async def test_create_file_empty(client: AsyncClient):
    file_content = b""
    files = {"file": ("empty.txt", io.BytesIO(file_content), "text/plain")}
    data = {"title": "Empty"}

    response = await client.post("/files", data=data, files=files)
    assert response.status_code == 400
    assert "empty" in response.json()["detail"]


async def test_get_file(client: AsyncClient):
    file_content = b"\x89PNG\r\n\x1a\npng data"
    files = {"file": ("image.png", io.BytesIO(file_content), "image/png")}
    data = {"title": "Get Test"}

    with patch("src.services.file_service.process_file_async.delay"):
        create_response = await client.post("/files", data=data, files=files)

    file_id = create_response.json()["id"]

    response = await client.get(f"/files/{file_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Get Test"


async def test_get_file_not_found(client: AsyncClient):
    response = await client.get("/files/nonexistent-id")
    assert response.status_code == 404


async def test_update_file(client: AsyncClient):
    file_content = b"\x89PNG\r\n\x1a\npng"
    files = {"file": ("file.png", io.BytesIO(file_content), "image/png")}
    data = {"title": "Original"}

    with patch("src.services.file_service.process_file_async.delay"):
        create_response = await client.post("/files", data=data, files=files)

    file_id = create_response.json()["id"]

    response = await client.patch(f"/files/{file_id}", json={"title": "Updated"})
    assert response.status_code == 200
    assert response.json()["title"] == "Updated"


async def test_delete_file(client: AsyncClient):
    file_content = b"\x89PNG\r\n\x1a\npng"
    files = {"file": ("delete.png", io.BytesIO(file_content), "image/png")}
    data = {"title": "Delete Me"}

    with patch("src.services.file_service.process_file_async.delay"):
        create_response = await client.post("/files", data=data, files=files)

    file_id = create_response.json()["id"]

    response = await client.delete(f"/files/{file_id}")
    assert response.status_code == 204

    get_response = await client.get(f"/files/{file_id}")
    assert get_response.status_code == 404


async def test_pagination_default(client: AsyncClient):
    response = await client.get("/files")
    assert response.status_code == 200
    data = response.json()
    assert "meta" in data
    assert data["meta"]["page"] == 1
    assert data["meta"]["per_page"] == 20


async def test_pagination_custom(client: AsyncClient):
    response = await client.get("/files?page=2&per_page=10")
    assert response.status_code == 200
    data = response.json()
    assert data["meta"]["page"] == 2
    assert data["meta"]["per_page"] == 10


async def test_pagination_invalid_page(client: AsyncClient):
    response = await client.get("/files?page=0")
    assert response.status_code == 422


async def test_pagination_per_page_too_large(client: AsyncClient):
    response = await client.get("/files?per_page=200")
    assert response.status_code == 422
