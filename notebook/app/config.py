from pathlib import Path

from patera import BaseConfig
from patera.database.sql import SqlDatabaseConfig


class Config(BaseConfig):
    """Settings for the notebook application."""

    BASE_PATH: str = str(Path(__file__).resolve().parent)
    NOTE_DB: SqlDatabaseConfig = SqlDatabaseConfig(
        DATABASE_URI="sqlite+aiosqlite:///notes.db",
        DATABASE_SESSION_NAME="notes_session",
        MIGRATE_CLI_NAME="notes_migrate",
        MIGRATE_DATABASE_MIGRATION_DIR="migrations",
    )
