# Small Pages

The blog application built in Chapters 17 to 21 of the Patera tutorial book. It has
accounts and roles, published and scheduled posts, comments, an administrative
interface, a cached public feed, a mail outbox, and scheduled jobs.

Patera and its extensions are installed from PyPI. You need
[uv](https://docs.astral.sh/uv/) and Python 3.13 or newer.

## Run it

From this folder:

```console
uv sync
cp .env.example .env
uv run patera cli migrate:init
uv run patera cli migrate:migrate
uv run patera cli accounts:create-admin admin@example.com Admin
uv run patera dev
```

All settings live in `.env`; `app/config.py` only declares them. `create-admin` asks for a password of 12 to 256 characters. Open
<http://localhost:3000> and sign in on the account page.

| Address | Purpose |
| --- | --- |
| `/` | Published posts |
| `/account` | Join, sign in, and grant roles as an administrator |
| `/write` | Writing desk for every signed-in account |
| `/admin/en/dashboard` | Admin, for administrators only |
| `/api/posts/` | Cached public JSON feed |
| `/health` | Database readiness check |

## Scheduled posts and mail

`.env.example` turns the background jobs off. Use one of these, never both:

- Run them in the web process: set `PATERA_ENABLE_JOBS=true` in `.env` and restart.
- Run them separately: start `uv run python scheduler.py` in a second terminal.

Mail stays in the outbox table until `PATERA_MAIL_ENABLED=true` is set and an SMTP
server is configured.

## Test it

```console
uv run pytest --basetemp=.test-data
```

The tests read `.env.test`, use temporary databases, and never send mail.
`tests/schema_helpers.py`
applies the migration files to those databases; the application itself uses the
`migrate` commands above.

## Requests from other sites

Another site can make a visitor's browser send requests to the blog. Three things keep
them from changing anything:

- Admin refuses changes that come from a page of another origin.
- Every change by a signed-in account needs the CSRF token of its session.
- Login and registration have no session yet. They accept only JSON, which a browser sends
  to another origin only after asking permission, and the blog gives none
  (`PATERA_CORS_ENABLED=false`). If you enable CORS, list only origins you trust.

## Follow the book step by step

| Folder | Chapter | Contents |
| --- | --- | --- |
| `checkpoints/data` | 17 | Models, migrations, and public pages |
| `checkpoints/accounts` | 18 | Adds accounts, roles, the writing desk, and comments |
| `app`, `scheduler.py` | 19 | The finished application |
| `tests` | 20 | The test suite |
| `Dockerfile`, `compose*.yaml`, `deploy`, `runtime.env.example` | 21 | Deployment |

The checkpoints hold only an `app` folder and an `.env.example`. Copy them into the
project you create in Chapter 17, which has its own `pyproject.toml`. Each step needs a
few more settings, so copy its `.env.example` as well. The tests also need `.env.test`.
When you add the
tests to that project, add this to its `pyproject.toml` as well:

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
```

## Deploy it

```console
uv export --frozen --no-dev --no-emit-project -o requirements.lock
cp runtime.env.example runtime.env
docker compose build --pull
docker compose run --rm --no-deps app patera cli migrate:migrate
docker compose run --rm app patera cli accounts:create-admin admin@example.com Admin
docker compose up -d --wait
```

The site is then on <http://localhost:8080>. Jobs are disabled in this setup, so
scheduled posts wait for a separate scheduler. Read Chapter 21 before exposing it to
the Internet: it covers HTTPS, settings, backups, and updates.
