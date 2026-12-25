from typing import TYPE_CHECKING

from app.database import NoteRepository
from pydantic import BaseModel

from patera import MediaType, Request, Response
from patera.controller import (
    Controller,
    RequestBody,
    consumes,
    get,
    path,
    post,
    produces,
    socket,
)
from patera.database.sql import transactional
from patera.injectable import Inject

if TYPE_CHECKING:
    from app import App  # noqa: F401 - used in quoted generic bases


class NoteIn(BaseModel):
    title: str


class Report(BaseModel):
    text: str


@path("/api/notes")
class NotesApi(Controller["App"]):
    notes: Inject[NoteRepository]

    @get("/")
    @produces(MediaType.APPLICATION_JSON)
    async def list_notes(self, req: Request) -> Response:
        return req.res.json([note.title for note in await self.notes.query.all()])

    @post("/")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON)
    @transactional
    async def add(self, req: Request, data: RequestBody[NoteIn]) -> Response:
        note = await self.notes.create_and_flush(title=data.title)
        return req.res.json({"id": note.id})


@path("/api/report")
class ReportApi(Controller["App"]):
    """What the page sees, printed to the phone's log for whoever tests it."""

    @post("/")
    @consumes(MediaType.APPLICATION_JSON)
    async def report(self, req: Request, data: RequestBody[Report]) -> Response:
        print(f"MOBILE_HELLO {data.text}", flush=True)
        return req.res.no_content()


@path("/ws")
class EchoSocket(Controller["App"]):
    @socket("/echo")
    async def echo(self, req: Request) -> None:
        if (await req.receive())["type"] != "websocket.connect":
            return
        await req.accept()
        while True:
            message = await req.receive()
            if message["type"] == "websocket.disconnect":
                break
            if "text" in message:
                await req.send({"type": "websocket.send", "text": message["text"]})
