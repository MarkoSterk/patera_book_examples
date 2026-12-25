# External API client

The catalogue client from Chapter 15 of the Patera tutorial. The remote service
is illustrative, so `catalogue_server.py` stands in for it.

## Run it

From this folder, start the stand-in catalogue:

```sh
cp .env.example .env
uv sync
uv run python catalogue_server.py
```

In a second terminal, start the application:

```sh
uv run patera dev
```

Open <http://127.0.0.1:5000/catalogue/7>. Any unknown number returns 404.
To create an item:

```sh
curl -X POST http://127.0.0.1:5000/catalogue -H "Content-Type: application/json" -d '{"title": "A pen"}'
```

## Test it

```sh
uv run pytest
```

The tests use a mock transport and need no network.
