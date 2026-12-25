# Application construction

The greeting application as Chapter 2 of the Patera tutorial leaves it, with a
service, nested settings and an extension.

## Run it

From this folder:

```sh
cp .env.example .env
uv sync
uv run patera dev
```

Open <http://127.0.0.1:5000/demo/> and `/demo/openapi/docs`.
