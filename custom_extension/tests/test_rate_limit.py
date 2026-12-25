import pytest
from patera import HttpStatus
from patera.testing import PateraTestClient

from app import App
from app.extensions.rate_limit import RateLimiter


@pytest.fixture(autouse=True)
def settings(tmp_path, monkeypatch):
    log_path = tmp_path / "logs" / "test.jsonl"
    monkeypatch.setenv("PATERA_LOG_FILES__PATH", str(log_path))
    monkeypatch.setenv("PATERA_RATE_LIMITER__LIMIT", "3")


@pytest.mark.asyncio
async def test_requests_over_the_limit_are_refused():
    async with PateraTestClient(App()) as client:
        for remaining in ("2", "1", "0"):
            res = await client.get("/api/v1/greetings/")
            assert res.status_code == HttpStatus.OK
            assert res.headers["x-ratelimit-remaining"] == remaining

        res = await client.get("/api/v1/greetings/")
        assert res.status_code == HttpStatus.TOO_MANY_REQUESTS
        assert res.json()["message"] == "Too many requests"
        assert int(res.headers["retry-after"]) >= 1


@pytest.mark.asyncio
async def test_paths_outside_the_prefix_are_not_limited():
    async with PateraTestClient(App()) as client:
        for _ in range(5):
            res = await client.get("/openapi/specs.json")
            assert res.status_code == HttpStatus.OK
            assert "x-ratelimit-remaining" not in res.headers


@pytest.mark.asyncio
async def test_one_limiter_per_application():
    application = App()
    limiter = application.get_extension(RateLimiter)
    assert limiter.configs.LIMIT == 3
    async with PateraTestClient(application) as client:
        await client.get("/api/v1/greetings/")
        assert limiter.tracked_clients == 1
    assert limiter.tracked_clients == 0  # the shutdown hook cleared it
    assert App().get_extension(RateLimiter) is not limiter
