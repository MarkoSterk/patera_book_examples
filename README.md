# Patera book examples

Example projects for the Patera tutorial book. Patera is an asynchronous Python
web framework; it and its extensions are installed from PyPI.

You need [uv](https://docs.astral.sh/uv/) and Python 3.13 or newer.

## Chapter projects

| Chapters | Folder | What it shows |
| --- | --- | --- |
| 1 | [`first_application`](first_application) | A JSON endpoint, a page and a stylesheet |
| 2 | [`application_construction`](application_construction) | Settings, services, injection and an extension |
| 3, 7 | [`requests_routing_validation`](requests_routing_validation) | Validated input, forms and uploads, with the greeting tests from Chapter 7 |
| 4 to 6 | [`core_features`](core_features) | Responses, middleware, a WebSocket and a command |
| 8, 9 | [`notebook`](notebook) | A database, repositories and migrations |
| 15 | [`external_api`](external_api) | A client for a remote API |
| 16 | [`custom_extension`](custom_extension) | A rate limiter extension |
| 17 to 21 | [`blog`](blog) | Small Pages, the blog the book builds, with its tests and deployment files |

Chapters 10 to 14 explain the extensions with short excerpts. The blog uses all of
them: authentication, Admin, email, background work and caching.

## Run a chapter project

Clone the repository, then work inside one project:

```sh
git clone https://github.com/MarkoSterk/patera_book_examples.git
cd patera_book_examples/first_application
cp .env.example .env
uv sync
uv run patera dev
```

Each project has its own dependencies and README. `notebook` and `blog` need their
migrations first, and `external_api` starts a small stand-in for the remote service;
their READMEs list the commands.

## Run the blog

From `blog`:

```sh
uv sync
cp .env.example .env
uv run patera cli migrate:init
uv run patera cli migrate:migrate
uv run patera cli accounts:create-admin admin@example.com Admin
uv run patera dev
```

Open <http://localhost:3000>. Run its tests with:

```sh
uv run pytest --basetemp=.test-data
```

`blog/checkpoints/data` and `blog/checkpoints/accounts` hold the application as
Chapters 17 and 18 leave it.

## Other applications

These go beyond the chapters. Most have a README with their own setup.

| Folder | What it is |
| --- | --- |
| [`quick_exams`](quick_exams) | An exam application with an instructor workspace, Admin and public exams |
| [`service_scopes`](service_scopes) | Application-scoped and request-scoped services |
| [`ai_chat`](ai_chat) | A support chat that answers from your documents; needs an OpenAI key |
| [`desktop_notes`](desktop_notes) | A notes program in a desktop window |
| [`desktop_ui_notes`](desktop_ui_notes) | A notes program with its interface written in Python |
| [`mobile_hello`](mobile_hello) | A test application for Android and iOS |
| [`basic_app`](basic_app) | A small application that tries out many core features |
