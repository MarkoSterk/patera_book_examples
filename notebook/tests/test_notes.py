import pytest
from patera import HttpStatus
from patera.testing import PateraTestClient

from app import App
from app.database import NoteDb
from app.models.note import Note
from app.repositories.notes import Notes


async def test_a_note_survives_a_restart():
    async with PateraTestClient(App()) as client:
        created = await client.post("/api/notes", json={"title": "First"})
        assert created.status_code == HttpStatus.CREATED

    async with PateraTestClient(App()) as client:
        read = await client.get(f"/api/notes/{created.json()['id']}")
        listed = await client.get("/api/notes")
    assert read.json()["title"] == "First"
    assert listed.json() == {"notes": [created.json()]}


async def test_invalid_and_missing_notes():
    async with PateraTestClient(App()) as client:
        invalid = await client.post("/api/notes", json={"title": ""})
        missing = await client.get("/api/notes/42")
    assert invalid.status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert missing.status_code == HttpStatus.NOT_FOUND


async def test_an_exception_after_flush_rolls_back():
    application = App()
    async with PateraTestClient(application):
        database = application.get_extension(NoteDb)
        notes = Notes(application)
        with pytest.raises(RuntimeError):
            async with database.session_scope():
                await notes.create_and_flush(title="Lost")
                assert len(await notes.titled("Lost")) == 1
                raise RuntimeError("after flush")
        async with database.session_scope():
            assert await Note.query().count() == 0


async def test_migrations_are_applied():
    application = App()
    async with PateraTestClient(application):
        database = application.get_extension(NoteDb)
        status = await database.migrations.status()
    assert not status.pending
