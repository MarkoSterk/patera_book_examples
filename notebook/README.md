# Notebook

A small notes API for Chapters 8 and 9 of the Patera tutorial: a database,
a model, a repository, transactions and migrations.

## Run it

From this folder, create the database before starting the server:

```sh
cp .env.example .env
uv sync
uv run patera cli notes_migrate:init
uv run patera cli notes_migrate:migrate
uv run patera cli notes_migrate:validate
uv run patera dev
```

Create a note, then read it:

```sh
curl -X POST http://127.0.0.1:5000/api/notes -H "Content-Type: application/json" -d '{"title": "First"}'
curl http://127.0.0.1:5000/api/notes
```

## Test it

```sh
uv run pytest
```

Every test migrates its own temporary database.
