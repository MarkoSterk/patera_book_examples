from pydantic import BaseModel, Field
from patera import HttpStatus, Request, Response
from patera.controller import Controller, get, path, post
from patera.database.sql import transactional
from patera.injectable import Inject

from app import App
from app.models.note import Note
from app.repositories.notes import Notes


class NoteInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)


@path("/api")
class NoteApi(Controller[App]):
    notes: Inject[Notes]

    @get("/notes")
    async def list_notes(self, req: Request) -> Response:
        notes = await Note.query().order_by(Note.id.desc()).limit(20).all()
        return req.res.json(
            {"notes": [{"id": note.id, "title": note.title} for note in notes]}
        )

    @get("/notes/<int:note_id>")
    async def detail(self, req: Request, note_id: int) -> Response:
        note = await Note.query().filter_by(id=note_id).one_or_none()
        if note is None:
            return req.res.json({"message": "No such note"}).status(
                HttpStatus.NOT_FOUND
            )
        return req.res.json({"id": note.id, "title": note.title})

    @post("/notes")
    @transactional
    async def create(self, req: Request) -> Response:
        data = await req.json()
        # Validate data before changing the session.
        req.validate(NoteInput, data)
        note = await self.notes.create_and_flush(title=data["title"])
        return req.res.json({"id": note.id, "title": note.title}).status(
            HttpStatus.CREATED
        )
