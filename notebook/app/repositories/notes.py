from patera.database.sql import Repository, query
from app.models.note import Note


class Notes(Repository[Note]):
    model = Note

    @query("SELECT * FROM notes WHERE title = :title")
    async def titled(self, title: str) -> list[Note]:
        pass
