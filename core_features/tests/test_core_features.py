from patera import HttpStatus
from patera.testing import PateraTestClient
from app import App

ALLOWED = "http://localhost:5173"
OTHER = "https://other.test"


async def test_responses():
    async with PateraTestClient(App()) as client:
        home = await client.get("/")
        download = await client.get("/download.csv")
        problem = await client.get("/problem")
        progress = await client.get("/progress")
        about = await client.get("/pages/about")
    assert "Hello, Ada!" in home.text
    assert "attachment" in download.headers["content-disposition"]
    assert problem.status_code == HttpStatus.NOT_FOUND
    assert progress.text == "Step 1\nStep 2\nStep 3\n"
    assert "About this tutorial" in about.text


async def test_each_request_has_its_own_id():
    async with PateraTestClient(App()) as client:
        first = await client.get("/")
        second = await client.get("/")
    assert first.headers["x-request-id"] != second.headers["x-request-id"]


async def test_cors_allows_only_the_configured_origin():
    preflight = {"Access-Control-Request-Method": "GET"}
    async with PateraTestClient(App()) as client:
        allowed = await client.options("/", headers={"Origin": ALLOWED, **preflight})
        rejected = await client.options("/", headers={"Origin": OTHER, **preflight})
        plain = await client.get("/", headers={"Origin": OTHER})
    assert allowed.status_code == HttpStatus.NO_CONTENT
    assert allowed.headers["access-control-allow-origin"] == ALLOWED
    assert rejected.status_code == HttpStatus.FORBIDDEN
    assert "access-control-allow-origin" not in plain.headers


async def test_socket_echo():
    incoming = iter([
        {"type": "websocket.connect"},
        {"type": "websocket.receive", "text": "hello"},
        {"type": "websocket.disconnect", "code": 1000},
    ])
    sent = []

    async def receive():
        return next(incoming)

    async def send(message):
        sent.append(message)

    app = App()
    async with PateraTestClient(app):
        await app({
            "type": "websocket", "path": "/live/echo", "scheme": "ws",
            "query_string": b"", "headers": [], "server": ("testserver", 80),
        }, receive, send)
    assert sent == [
        {"type": "websocket.accept"},
        {"type": "websocket.send", "text": "hello"},
    ]
