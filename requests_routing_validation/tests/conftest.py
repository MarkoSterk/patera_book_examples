import pytest


@pytest.fixture(autouse=True)
def log_files(tmp_path, monkeypatch):
    path = tmp_path / "logs" / "test.jsonl"
    monkeypatch.setenv("PATERA_LOG_FILES__PATH", str(path))
    monkeypatch.setenv("PATERA_LOG_FILES__ENQUEUE", "false")
    return path
