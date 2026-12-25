# Core features

Responses, templates, middleware, CORS, streaming, a WebSocket and a command,
for Chapters 4 to 6 of the Patera tutorial.

## Run it

From this folder:

```sh
cp .env.example .env
uv sync
uv run patera dev
```

Open <http://localhost:3000/>, `/download.csv`, `/problem`, `/progress`,
`/records` and `/pages/about`. The WebSocket is at `/live/echo`.

Run the command from Chapter 6:

```sh
uv run patera cli greetings:repeat Ada 3
```

The tests for Chapter 7's greeting routes are in
[`requests_routing_validation`](../requests_routing_validation).

## Test it

```sh
uv run pytest
```
