"""SQLite schema setup for isolated tests; readers use Patera migration commands."""
import hashlib
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]


class TestSchema:
    __test__ = False

    @staticmethod
    def migrate(path):
        directory = ROOT / "app" / "migrations"
        with sqlite3.connect(path) as connection:
            connection.execute("PRAGMA foreign_keys=ON")
            connection.execute("CREATE TABLE IF NOT EXISTS book_migrations "
                               "(name TEXT PRIMARY KEY, checksum TEXT NOT NULL)")
            for migration in sorted(directory.glob("V*__*.sql")):
                source = migration.read_text(encoding="utf-8")
                checksum = hashlib.sha256(source.encode("utf-8")).hexdigest()
                row = connection.execute("SELECT checksum FROM book_migrations WHERE name=?",
                                         (migration.name,)).fetchone()
                if row:
                    if row[0] != checksum:
                        raise RuntimeError(f"Applied migration changed: {migration.name}")
                    continue
                # scripts use plain statements without embedded semicolons.
                connection.execute("BEGIN")
                try:
                    for statement in source.split(";"):
                        if statement.strip():
                            connection.execute(statement)
                    connection.execute("INSERT INTO book_migrations VALUES (?, ?)",
                                       (migration.name, checksum))
                    connection.commit()
                except Exception:
                    connection.rollback()
                    raise
                print(f"Applied {migration.name}")

