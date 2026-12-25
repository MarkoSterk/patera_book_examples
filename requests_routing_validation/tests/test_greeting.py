import pytest

from patera import HttpStatus
from patera.testing import PateraTestClient
from app import App


@pytest.mark.asyncio
async def test_greeting(monkeypatch):
    monkeypatch.setenv("PATERA_GREETING_SERVICE__PREFIX", "Welcome")
    async with PateraTestClient(App()) as client:
        response = await client.get("/demo/api/v1/requests/2/Ada")

    assert response.status_code == HttpStatus.OK
    assert response.json() == {"messages": ["Welcome, Ada!"] * 2}


@pytest.mark.asyncio
async def test_name_is_required():
    async with PateraTestClient(App()) as client:
        response = await client.post(
            "/demo/api/v1/submissions/", json={},
        )
    assert response.status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert response.json()["detail"]
