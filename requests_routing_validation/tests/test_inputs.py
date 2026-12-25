import pytest

from patera import HttpStatus
from patera.testing import PateraTestClient
from app import App

BASE = "/demo/api/v1"

pytestmark = pytest.mark.asyncio


async def test_batch_reports_the_position_of_an_invalid_item():
    async with PateraTestClient(App()) as client:
        valid = await client.post(BASE + "/batches/", json=[{"name": "Ada"}])
        invalid = await client.post(
            BASE + "/batches/", json=[{"name": "Ada"}, {"name": ""}],
        )
    assert len(valid.json()["messages"]) == 1
    assert invalid.status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert invalid.json()["detail"][0]["loc"] == ["body", 1, "name"]


async def test_document_must_be_a_pdf():
    async with PateraTestClient(App()) as client:
        accepted = await client.post(
            BASE + "/documents/", data={"title": "Report"},
            files={"document": ("report.pdf", b"%PDF", "application/pdf")},
        )
        rejected = await client.post(
            BASE + "/documents/", data={"title": "Report"},
            files={"document": ("note.txt", b"hello", "text/plain")},
        )
    assert accepted.json()["document"] == "report.pdf"
    assert rejected.status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert rejected.json()["detail"][0]["loc"] == ["files", "document"]


async def test_theme_cookie_is_validated():
    async with PateraTestClient(App()) as client:
        dark = await client.get(BASE + "/client/", headers={"Cookie": "theme=dark"})
        blue = await client.get(BASE + "/client/", headers={"Cookie": "theme=blue"})
    assert dark.json()["theme"] == "dark"
    assert blue.status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert blue.json()["detail"][0]["loc"] == ["cookie", "theme"]
