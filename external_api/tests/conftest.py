import json

import httpx
import pytest

from app.services.catalogue import Catalogue


@pytest.fixture(autouse=True)
def remote(tmp_path, monkeypatch):
    """Answers for the remote service; returns the requests it received."""
    monkeypatch.setenv("PATERA_CATALOGUE_URL", "https://catalogue.invalid")
    monkeypatch.setenv(
        "PATERA_LOG_FILES__PATH", str(tmp_path / "logs" / "test.jsonl")
    )
    received: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        received.append(request)
        if request.method == "POST":
            title = json.loads(request.content)["title"]
            return httpx.Response(201, json={"id": 8, "title": title})
        if request.url.path == "/items/7":
            return httpx.Response(200, json={"id": 7, "title": "A notebook"})
        if request.url.path == "/items/9":
            return httpx.Response(200, json={"id": 9})  # no title
        return httpx.Response(404, json={"message": "not found"})

    def create_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.MockTransport(handler))

    monkeypatch.setattr(Catalogue, "create_client", create_client)
    return received
