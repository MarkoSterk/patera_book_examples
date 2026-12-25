from patera.database.sql import SqlDatabase, SqlDatabaseManager
from patera.migrate import Migrate

from .models.note import Note  # noqa: F401  (maps the class)


class NoteDb(SqlDatabase, Migrate):
    __db_name__ = "notes"


class Databases(SqlDatabaseManager):
    databases = [NoteDb]
