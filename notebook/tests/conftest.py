import pytest

from app import App


@pytest.fixture(autouse=True)
def notebook(tmp_path, monkeypatch):
    """A migrated temporary database and a log file for every test."""
    database = (tmp_path / "notes.db").as_posix()
    monkeypatch.setenv(
        "PATERA_NOTE_DB__DATABASE_URI", f"sqlite+aiosqlite:///{database}"
    )
    monkeypatch.setenv(
        "PATERA_LOG_FILES__PATH", str(tmp_path / "logs" / "test.jsonl")
    )
    App(cli_mode=True).run_cli("notes_migrate:migrate")
