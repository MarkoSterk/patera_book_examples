from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from patera.database.sql import (
    DeclarativeBaseModel,
    Repository,
    SqlDatabase,
    SqlDatabaseManager,
)


class NotesDb(SqlDatabase):
    __db_name__ = "notes"

    def init(self) -> None:
        super().init()
        self.app.add_on_startup_method(self.create_tables)

    async def create_tables(self) -> None:
        async with self.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)


class Databases(SqlDatabaseManager):
    databases = [NotesDb]


class Base(DeclarativeBaseModel):
    __abstract__ = True
    __db_name__ = "notes"


class Note(Base):
    __tablename__ = "notes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(200))


class NoteRepository(Repository[Note]):
    model = Note


class UserRepository(Repository[User]):
    model = User
