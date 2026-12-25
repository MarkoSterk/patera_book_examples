# Custom extension

The rate limiter extension from Chapter 16 of the Patera tutorial.

## Run it

From this folder:

```sh
cp .env.example .env
uv sync
uv run patera dev
```

Request <http://127.0.0.1:5000/api/v1/greetings/> six times within a minute. The
sixth answer is 429, because `app/config.py` sets the limit to 5.

## Test it

```sh
uv run pytest
```
