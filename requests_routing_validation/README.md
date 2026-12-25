# Requests, routing and validation

The application from Chapter 3 of the Patera tutorial, with the greeting tests
from Chapter 7.

## Run it

From this folder:

```sh
cp .env.example .env
uv sync
uv run patera dev
```

Open <http://127.0.0.1:5000/demo/openapi/docs> to try every endpoint.

## Test it

```sh
uv run pytest
```
