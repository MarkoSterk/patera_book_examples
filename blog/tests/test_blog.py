from datetime import timedelta
from pathlib import Path
from typing import cast
import asyncio
import hashlib
import json
import re
import sqlite3
import pytest
from patera import HttpStatus

ROOT = Path(__file__).resolve().parents[1]

from app import App
from app.extensions import Jobs
from app.extensions.blog_db import BlogDb
from app.models import Comment, LoginSession, Outbox, Post, User
from app.utils import BlogTime
from tests.schema_helpers import TestSchema
from patera.testing import PateraTestClient

PASSWORD = "a-good-tutorial-password"
ORIGIN = {"Origin": "http://localhost:3000"}  # What a browser adds to Admin's own requests.


@pytest.fixture(autouse=True)
def log_files(tmp_path, monkeypatch):
    """Keeps each test's JSON Lines log file out of the application folder."""
    path = tmp_path / "logs" / "blog.jsonl"
    monkeypatch.setenv("PATERA_LOG_FILES__PATH", str(path))
    monkeypatch.setenv("PATERA_LOG_FILES__ENQUEUE", "false")
    return path


async def test_account_cli_dispatch_and_duplicate(client, monkeypatch, capsys):
    monkeypatch.setattr("app.cli.accounts_cli.getpass.getpass", lambda prompt: PASSWORD)
    setup = App(cli_mode=True)
    await asyncio.to_thread(setup.run_cli, "accounts:create-admin",
                            command_args=["operator@example.com", "Operator"])
    assert "Created administrator operator@example.com" in capsys.readouterr().out
    response = await client.post("/api/accounts/login", json={
        "email": "operator@example.com", "password": PASSWORD,
    })
    assert response.status_code == HttpStatus.OK
    assert (await client.get("/api/accounts/me")).json()["role"] == "admin"
    with pytest.raises(SystemExit) as failure:
        await asyncio.to_thread(setup.run_cli, "accounts:create-admin",
                                command_args=["operator@example.com", "Replacement"])
    assert failure.value.code == 1
    assert "Account already exists; no role was changed" in capsys.readouterr().err
    response = await client.get("/api/accounts/me")
    assert response.json()["username"] == "Operator"


@pytest.fixture
async def client(tmp_path, monkeypatch):
    database = tmp_path / "blog.db"
    monkeypatch.setenv("PATERA_BLOG_DB__DATABASE_URI", "sqlite+aiosqlite:///" + database.as_posix())
    monkeypatch.setenv("PATERA_ENABLE_JOBS", "false")
    TestSchema.migrate(database)
    monkeypatch.setattr("app.cli.accounts_cli.getpass.getpass", lambda prompt: PASSWORD)
    setup = App(cli_mode=True)
    command = setup._cli_controllers["accounts"].find_method("create-admin")
    assert command is not None
    await command("admin@example.com", "Admin")
    application = App()
    async with PateraTestClient(application, base_url=ORIGIN["Origin"]) as client:
        yield client


async def login(client, email="admin@example.com"):
    response = await client.post("/api/accounts/login", json={"email": email, "password": PASSWORD})
    assert response.status_code == HttpStatus.OK, response.text
    return {"X-CSRF-Token": response.json()["csrf"]}


async def register(client, email="ada@example.com"):
    response = await client.post("/api/accounts/register", json={
        "email": email, "username": "Ada", "password": PASSWORD,
    })
    assert response.status_code == HttpStatus.CREATED, response.text
    assert response.json()["role"] == "reader"
    return response.json()["id"]


async def promote(client, user_id, role):
    headers = await login(client)
    response = await client.patch(f"/api/accounts/{user_id}/role", headers=headers, json={"role": role})
    assert response.status_code == HttpStatus.OK, response.text


def draft(slug="first-post"):
    return {"title": "A small beginning", "slug": slug,
            "body": "Hello, Patera!\n<script>alert('no')</script>", "tags": "python, tutorial"}


async def create(client, headers, slug="first-post"):
    data = draft(slug)
    data["publish_at"] = (BlogTime.utc_now() + timedelta(days=1)).isoformat() + "Z"
    response = await client.post("/api/posts/", headers=headers, json=data)
    assert response.status_code == HttpStatus.CREATED, response.text
    return response.json()["id"]


def admin_requests(client, methods):
    """Every Admin route with one of the methods, filled with sample values."""
    router = client.app.router
    for rule in router.url_map.iter_rules():
        if not rule.rule.startswith("/admin/") or "_static" in rule.rule:
            continue
        url = re.sub(r"<(?:\w+:)?(\w+)>", lambda m: ADMIN_VALUES.get(m[1], "x"), rule.rule)
        for method in methods & (rule.methods or set()):
            yield method, url


ADMIN_VALUES = {"lang": "en", "db_name": "blog", "model_name": "Post", "pk_values_str": "id/1",
                "manager": "JOBS", "job_id": "publish_due"}
CHANGING = {"POST", "PUT", "PATCH", "DELETE"}


async def assert_admin_closed(client):
    """The signed-in account gets into no Admin page or action."""
    requests = list(admin_requests(client, CHANGING | {"GET"}))
    assert len(requests) > 20
    for method, url in requests:
        if url.rstrip("/") == "/admin/en" or url.endswith("/unauthorized"):
            continue  # The sign-in page and the "no access" page.
        response = await client.request(method, url, headers=ORIGIN)
        if response.status_code != HttpStatus.FORBIDDEN:
            assert response.status_code == HttpStatus.SEE_OTHER, (method, url, response.text)
            assert response.headers["location"].endswith("/unauthorized"), (method, url)


async def test_admin_accepts_changes_only_from_its_own_origin(client):
    await login(client)
    requests = list(admin_requests(client, CHANGING))
    assert len(requests) > 10
    for method, url in requests:
        for headers in ({"Origin": "https://other.test"}, {"Origin": "null"},
                        {"Sec-Fetch-Site": "cross-site"}, {"Sec-Fetch-Site": "same-site"},
                        {**ORIGIN, "Sec-Fetch-Site": "same-site"}):
            response = await client.request(method, url, headers=headers)
            assert response.status_code == HttpStatus.FORBIDDEN, (method, url, headers)
            assert "Cross-origin request denied" in response.text
    for number, headers in enumerate((ORIGIN, {"Sec-Fetch-Site": "same-origin"})):
        response = await client.post(
            "/admin/en/databases/blog/model/Post/create", headers=headers,
            files={name: (None, value) for name, value in draft(f"own-page-{number}").items()})
        assert response.status_code == HttpStatus.SEE_OTHER, response.text


async def test_other_sites_cannot_send_login_or_registration(client):
    # A page may send these types to another origin without asking first.
    data = {"email": "admin@example.com", "password": PASSWORD}
    for url, body in (("login", data), ("register", {**data, "username": "Eve"})):
        for media_type in ("text/plain", "application/x-www-form-urlencoded", "multipart/form-data"):
            response = await client.post(f"/api/accounts/{url}", content=json.dumps(body),
                                         headers={"Content-Type": media_type})
            assert response.status_code == HttpStatus.UNSUPPORTED_MEDIA_TYPE
        # For JSON the browser asks, and the blog does not agree.
        response = await client.options(f"/api/accounts/{url}", headers={
            "Origin": "https://other.test", "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type"})
        assert "access-control-allow-origin" not in response.headers


@pytest.mark.parametrize("choice", ["omitted", "null", "past", "now", "future", "offset"])
async def test_publication_date_on_creation(client, monkeypatch, choice):
    await register(client)
    headers = await login(client, "ada@example.com")
    now = BlogTime.utc_now()
    monkeypatch.setattr(BlogTime, "utc_now", staticmethod(lambda: now))
    data = draft("dated-post")
    selected = now
    if choice == "null":
        data["publish_at"] = None
    elif choice not in {"omitted", "null"}:
        selected = now + timedelta(days=1 if choice in {"future", "offset"} else -1 if choice == "past" else 0)
        data["publish_at"] = selected.isoformat() + "Z"
        if choice == "offset":
            data["publish_at"] = (selected + timedelta(hours=2)).isoformat() + "+02:00"
    response = await client.post("/api/posts/", headers=headers, json=data)
    assert response.status_code == HttpStatus.CREATED, response.text
    post = response.json()
    scheduled = selected > now
    assert post["status"] == ("scheduled" if scheduled else "published")
    assert post["publish_at"] == selected.isoformat() + "Z"
    post_id = post["id"]
    public = await client.get("/posts/dated-post")
    assert public.status_code == (HttpStatus.NOT_FOUND if scheduled else HttpStatus.OK)
    feed = await client.get("/api/posts/")
    assert len(feed.json()["posts"]) == (0 if scheduled else 1)
    # Editing contents does not reset the saved publication date.
    assert (await client.put(f"/api/posts/{post_id}", headers=headers, json=draft("dated-post"))).status_code == HttpStatus.OK
    saved = (await client.get("/api/posts/mine")).json()["posts"][0]
    assert saved["publish_at"] == post["publish_at"] and saved["status"] == post["status"]
    if scheduled:
        await client.get("/api/posts/")
        assert (await client.get("/api/posts/")).headers["x-cache"] == "HIT"
        monkeypatch.setattr(BlogTime, "utc_now", staticmethod(lambda: selected + timedelta(seconds=1)))
        await client.app.get_extension(Jobs).publish_due()
        feed = await client.get("/api/posts/")
        assert feed.headers["x-cache"] == "MISS" and len(feed.json()["posts"]) == 1
        assert (await client.get("/posts/dated-post")).status_code == HttpStatus.OK


@pytest.mark.parametrize("value", ["2030-01-01T09:00:00", "not-a-date"])
async def test_invalid_publication_date(client, value):
    await register(client)
    headers = await login(client, "ada@example.com")
    data = draft("invalid-date")
    data["publish_at"] = value
    assert (await client.post("/api/posts/", headers=headers, json=data)).status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert (await client.get("/api/posts/mine")).json()["posts"] == []


async def test_accounts_roles_and_logout(client):
    assert (await client.get("/api/accounts/me")).status_code == HttpStatus.UNAUTHORIZED
    user_id = await register(client)
    headers = await login(client, "ada@example.com")
    assert (await client.post("/api/posts/", headers=headers, json=draft("reader-post"))).status_code == HttpStatus.CREATED
    await assert_admin_closed(client)
    assert (await client.post("/api/accounts/logout")).status_code == HttpStatus.FORBIDDEN
    token = client.client.cookies.get("blog_session")
    assert (await client.post("/api/accounts/logout", headers=headers)).status_code == HttpStatus.NO_CONTENT
    assert (await client.get("/api/accounts/me")).status_code == HttpStatus.UNAUTHORIZED
    replay = await client.get("/api/accounts/me", headers={"Cookie": "blog_session=" + token})
    assert replay.status_code == HttpStatus.UNAUTHORIZED
    await promote(client, user_id, "author")
    headers = await login(client, "ada@example.com")
    assert (await client.get("/api/accounts/me")).json()["role"] == "author"
    assert (await client.post("/api/posts/", headers=headers, json=draft())).status_code == HttpStatus.CREATED


async def public_post(client, headers, slug="commented-post"):
    response = await client.post("/api/posts/", headers=headers, json=draft(slug))
    assert response.status_code == HttpStatus.CREATED
    return response.json()["id"]


async def test_comments_are_public_but_require_login_to_create(client):
    headers = await login(client)
    post_id = await public_post(client, headers)
    url = f"/api/posts/{post_id}/comments/"
    await client.post("/api/accounts/logout", headers=headers)
    assert (await client.get(url)).json() == {"comments": []}
    assert (await client.post(url, json={"body": "Anonymous"})).status_code == HttpStatus.UNAUTHORIZED
    reader_id = await register(client)
    headers = await login(client, "ada@example.com")
    text = "Hello! <script>alert('no')</script>"
    response = await client.post(url, headers=headers, json={"body": text})
    assert response.status_code == HttpStatus.CREATED, response.text
    comment = response.json()
    assert comment["post_id"] == post_id and comment["author_id"] == reader_id
    assert comment["author"] == "Ada" and comment["body"] == text
    assert comment["created_at"].endswith("Z")
    assert (await client.post(url, json={"body": "No token"})).status_code == HttpStatus.FORBIDDEN
    await client.post(url, headers=headers, json={"body": "Second comment"})
    page = await client.get("/posts/commented-post")
    assert page.status_code == HttpStatus.OK and 'id="comment-form"' in page.text
    assert "<script>alert('no')</script>" not in page.text
    await client.post("/api/accounts/logout", headers=headers)
    rows = (await client.get(url)).json()["comments"]
    assert [row["body"] for row in rows] == [text, "Second comment"]


@pytest.mark.parametrize("data", [{"body": ""}, {"body": "   "},
                                   {"body": "x" * 2001}, {"body": "Hi", "author_id": 1}])
async def test_comment_validation(client, data):
    headers = await login(client)
    post_id = await public_post(client, headers)
    url = f"/api/posts/{post_id}/comments/"
    assert (await client.post(url, headers=headers, json=data)).status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert (await client.get(url)).json()["comments"] == []


@pytest.mark.parametrize("exists", [True, False])
async def test_comments_do_not_expose_private_or_missing_posts(client, exists):
    headers = await login(client)
    post_id = await create(client, headers) if exists else 999999
    url = f"/api/posts/{post_id}/comments/"
    assert (await client.get(url)).status_code == HttpStatus.NOT_FOUND
    assert (await client.post(url, headers=headers, json={"body": "Hi"})).status_code == HttpStatus.NOT_FOUND
    await client.post("/api/accounts/logout", headers=headers)
    assert (await client.get(url)).status_code == HttpStatus.NOT_FOUND


async def test_sqlite_connection_settings(client):
    # BLOG_DB enables foreign keys (the comment cascade relies on them) and
    # sets how long a writer waits for another connection's lock.
    database = client.app.extensions["blog"]
    async with database.engine.connect() as connection:
        foreign_keys = (await connection.exec_driver_sql("PRAGMA foreign_keys")).scalar()
        busy_timeout = (await connection.exec_driver_sql("PRAGMA busy_timeout")).scalar()
    assert (foreign_keys, busy_timeout) == (1, 5000)


async def test_post_deletion_removes_comments(client):
    headers = await login(client)
    post_id = await public_post(client, headers)
    response = await client.post(f"/api/posts/{post_id}/comments/", headers=headers, json={"body": "Hi"})
    assert response.status_code == HttpStatus.CREATED
    assert (await client.delete(f"/api/posts/{post_id}", headers=headers)).status_code == HttpStatus.NO_CONTENT
    assert (await client.get(f"/api/posts/{post_id}/comments/")).status_code == HttpStatus.NOT_FOUND
    async with client.app.extensions["blog"].create_session() as session:
        assert await Comment.query(session).filter_by(post_id=post_id).all() == []


async def test_publishing_cache_and_html(client):
    headers = await login(client)
    post_id = await create(client, headers)
    assert (await client.get("/api/posts/")).json()["posts"] == []
    assert (await client.get("/posts/first-post")).status_code == HttpStatus.NOT_FOUND
    response = await client.post(f"/api/posts/{post_id}/publish", headers=headers, json={})
    assert response.status_code == HttpStatus.OK, response.text
    first = await client.get("/api/posts/")
    second = await client.get("/api/posts/")
    assert first.headers["x-cache"] == "MISS"
    assert second.headers["x-cache"] == "HIT"
    assert second.json()["posts"][0]["id"] == post_id
    page = await client.get("/posts/first-post")
    assert page.status_code == HttpStatus.OK
    assert "&lt;script&gt;" in page.text and "<script>alert" not in page.text
    data = draft()
    data["title"] = "An improved beginning"
    assert (await client.put(f"/api/posts/{post_id}", headers=headers, json=data)).status_code == HttpStatus.OK
    latest = await client.get("/api/posts/")
    assert latest.headers["x-cache"] == "MISS"
    assert latest.json()["posts"][0]["title"] == data["title"]


async def test_ownership_validation_and_csrf(client):
    author_id = await register(client)
    await promote(client, author_id, "author")
    admin_headers = await login(client)
    post_id = await create(client, admin_headers)
    headers = await login(client, "ada@example.com")
    assert (await client.put(f"/api/posts/{post_id}", headers=headers, json=draft())).status_code == HttpStatus.FORBIDDEN
    assert (await client.post("/api/posts/", json=draft("no-token"))).status_code == HttpStatus.FORBIDDEN
    assert (await client.post("/api/posts/", headers=headers, json={"title": "bad"})).status_code == HttpStatus.UNPROCESSABLE_ENTITY
    assert (await client.post("/api/posts/", headers=headers, json=draft())).status_code == HttpStatus.CONFLICT
    assert (await client.post(f"/api/posts/{post_id}/publish", headers=headers, json={})).status_code == HttpStatus.FORBIDDEN
    mine = await client.get("/api/posts/mine")
    assert mine.json()["posts"] == []


@pytest.mark.parametrize("state", ["published", "scheduled"])
async def test_reader_owns_posts_and_can_delete(client, state):
    admin_headers = await login(client)
    other_id = await create(client, admin_headers, "someone-elses-post")
    await register(client)
    headers = await login(client, "ada@example.com")
    post_id = await create(client, headers, "my-post")
    if state != "draft":
        admin_headers = await login(client)
        publication = {"publish_at": (BlogTime.utc_now() + timedelta(days=1)).isoformat() + "Z"} if state == "scheduled" else {}
        response = await client.post(f"/api/posts/{post_id}/publish", headers=admin_headers, json=publication)
        assert response.status_code == HttpStatus.OK
        headers = await login(client, "ada@example.com")
    changed = draft("my-post")
    changed["title"] = "My revised post"
    assert (await client.put(f"/api/posts/{post_id}", headers=headers, json=changed)).status_code == HttpStatus.OK
    assert (await client.put(f"/api/posts/{other_id}", headers=headers, json=draft())).status_code == HttpStatus.FORBIDDEN
    assert (await client.delete(f"/api/posts/{other_id}", headers=headers)).status_code == HttpStatus.FORBIDDEN
    assert (await client.delete(f"/api/posts/{post_id}")).status_code == HttpStatus.FORBIDDEN
    assert (await client.get("/api/posts/mine")).json()["posts"][0]["title"] == changed["title"]
    if state == "published":
        await client.get("/api/posts/")
        assert (await client.get("/api/posts/")).headers["x-cache"] == "HIT"
    removed = await client.delete(f"/api/posts/{post_id}", headers=headers)
    assert removed.status_code == HttpStatus.NO_CONTENT and not removed.content
    assert (await client.get("/api/posts/mine")).json()["posts"] == []
    if state == "published":
        feed = await client.get("/api/posts/")
        assert feed.headers["x-cache"] == "MISS" and feed.json()["posts"] == []
    assert (await client.get("/posts/my-post")).status_code == HttpStatus.NOT_FOUND
    assert (await client.delete(f"/api/posts/{post_id}", headers=headers)).status_code == HttpStatus.NOT_FOUND
    await client.post("/api/accounts/logout", headers=headers)
    assert (await client.delete(f"/api/posts/{other_id}")).status_code == HttpStatus.UNAUTHORIZED
    admin_headers = await login(client)
    assert (await client.delete(f"/api/posts/{other_id}", headers=admin_headers)).status_code == HttpStatus.NO_CONTENT


@pytest.mark.parametrize("role", ["reader", "author", "editor"])
async def test_non_administrators_cannot_use_admin(client, role):
    user_id = await register(client)
    if role != "reader":
        await promote(client, user_id, role)
    await login(client, "ada@example.com")
    await assert_admin_closed(client)
    desk = await client.get("/write")
    assert desk.status_code == HttpStatus.OK and 'data-method="DELETE"' in desk.text
    assert ('Publish as an editor' in desk.text) == (role == "editor")


async def test_session_expiry_and_role_refresh(client):
    user_id = await register(client)
    await login(client, "ada@example.com")
    token = client.client.cookies.get("blog_session")
    database = client.app.extensions["blog"]
    async with database.create_session() as session:
        user = await session.get(User, user_id)
        user.role = "author"
        await session.commit()
    assert (await client.get("/api/accounts/me")).json()["role"] == "author"
    async with database.create_session() as session:
        stored = await session.get(LoginSession, hashlib.sha256(token.encode()).hexdigest())
        stored.expires_at = BlogTime.utc_now() - timedelta(seconds=1)
        await session.commit()
    assert (await client.get("/api/accounts/me")).status_code == HttpStatus.UNAUTHORIZED


async def test_scheduler_and_outbox(client, monkeypatch):
    await register(client)
    headers = await login(client)
    post_id = await create(client, headers)
    database = client.app.extensions["blog"]
    async with database.create_session() as session:
        post = await session.get(Post, post_id)
        post.status = "scheduled"
        post.publish_at = BlogTime.utc_now() - timedelta(seconds=1)
        await session.commit()
    jobs = client.app.get_extension(Jobs)
    await jobs.publish_due()
    await jobs.publish_due()
    assert len((await client.get("/api/posts/")).json()["posts"]) == 1
    messages = []

    class SMTP:
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return False
        async def send_message(self, message): messages.append(message)

    client.app.configs.MAIL_ENABLED = True
    monkeypatch.setattr(client.app.get_extension(Jobs).mail, "get_client", lambda: SMTP())
    await jobs.deliver_mail()
    await jobs.deliver_mail()
    assert len(messages) == 1
    assert messages[0]["To"] == "ada@example.com"
    async with database.create_session() as session:
        row = await Outbox.query(session).first()
        assert row is not None and row.sent_at is not None


async def test_admin_crud_invalidation_and_guard(client):
    headers = await login(client)
    dashboard = await client.get("/admin/en/dashboard")
    assert dashboard.status_code == HttpStatus.OK, dashboard.text
    assert "window.fetch =" not in dashboard.text
    route = "/admin/en/databases/blog/model/Post"
    assert (await client.get(route)).status_code == HttpStatus.OK
    # Multipart create follows the bundled form's protocol.
    response = await client.post(route + "/create", headers=ORIGIN,
        files={name: (None, value) for name, value in draft("admin-post").items()})
    assert response.status_code == HttpStatus.SEE_OTHER, response.text
    posts = (await client.get("/api/posts/mine")).json()["posts"]
    post_id = posts[0]["id"]
    assert posts[0]["status"] == "published" and posts[0]["publish_at"] is not None
    assert (await client.get("/api/posts/")).json()["posts"][0]["id"] == post_id
    await client.post(f"/api/posts/{post_id}/publish", headers=headers, json={})
    await client.get("/api/posts/")
    assert (await client.get("/api/posts/")).headers["x-cache"] == "HIT"
    data = draft("admin-post")
    data["title"] = "Edited in Admin"
    response = await client.put(route + f"/pk/id/{post_id}", headers=ORIGIN,
                               data=data)
    assert response.status_code == HttpStatus.SEE_OTHER, response.text
    feed = await client.get("/api/posts/")
    assert feed.headers["x-cache"] == "MISS"
    assert feed.json()["posts"][0]["title"] == "Edited in Admin"
    assert (await client.delete(route + f"/pk/id/{post_id}", headers=ORIGIN)).status_code == HttpStatus.SEE_OTHER
    assert (await client.get("/api/posts/")).json()["posts"] == []


def test_migrations_are_repeatable_and_preserve_data(tmp_path):
    path = tmp_path / "migration.db"
    TestSchema.migrate(path)
    with sqlite3.connect(path) as connection:
        assert connection.execute("SELECT count(*) FROM book_migrations").fetchone()[0] == 3
        connection.execute("INSERT INTO users VALUES (1, 'a@example.com', 'Ada', 'hash', 'reader')")
    TestSchema.migrate(path)
    with sqlite3.connect(path) as connection:
        assert connection.execute("SELECT username FROM users WHERE id=1").fetchone()[0] == "Ada"


def test_comments_migration_upgrades_existing_blog(tmp_path):
    path = tmp_path / "older-blog.db"
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE book_migrations (name TEXT PRIMARY KEY, checksum TEXT NOT NULL)")
        for name in ("V1_0__blog.sql", "V2_0__post_indexes.sql"):
            source = (ROOT / "app/migrations" / name).read_text(encoding="utf-8")
            connection.executescript(source)
            connection.execute("INSERT INTO book_migrations VALUES (?, ?)",
                               (name, hashlib.sha256(source.encode()).hexdigest()))
            connection.commit()
        connection.execute("INSERT INTO users VALUES (1, 'a@example.com', 'Ada', 'hash', 'reader')")
        connection.execute("INSERT INTO posts (id,author_id,title,slug,body,status,created_at) "
                           "VALUES (1,1,'Existing post','existing-post','Keep me','published','2026-01-01')")
    TestSchema.migrate(path)
    TestSchema.migrate(path)
    with sqlite3.connect(path) as connection:
        assert connection.execute("SELECT body FROM posts WHERE id=1").fetchone()[0] == "Keep me"
        assert connection.execute("SELECT count(*) FROM comments").fetchone()[0] == 0
        assert connection.execute("SELECT count(*) FROM book_migrations").fetchone()[0] == 3


async def test_comments_return_latest_fifty_in_reading_order(client):
    headers = await login(client)
    post_id = await public_post(client, headers)
    user_id = (await client.get("/api/accounts/me")).json()["id"]
    async with client.app.extensions["blog"].create_session() as session:
        session.add_all([Comment(post_id=post_id, author_id=user_id, body=f"Comment {number}")
                         for number in range(51)])
        await session.commit()
    rows = (await client.get(f"/api/posts/{post_id}/comments/")).json()["comments"]
    assert len(rows) == 50
    assert rows[0]["body"] == "Comment 1" and rows[-1]["body"] == "Comment 50"


async def test_patera_pyway_commands(tmp_path, monkeypatch):
    import shutil
    directory = tmp_path / "migrations"
    directory.mkdir()
    for source in (ROOT / "app" / "migrations").glob("V*__*.sql"):
        shutil.copy2(source, directory / source.name)
    path = tmp_path / "pyway.db"
    monkeypatch.setenv("PATERA_BLOG_DB__DATABASE_URI", "sqlite+aiosqlite:///" + path.as_posix())
    monkeypatch.setenv("PATERA_BLOG_DB__MIGRATE_DATABASE_MIGRATION_DIR", str(directory))
    application = App(cli_mode=True)
    migration = cast(BlogDb, application.extensions["blog"])._migrate
    migration._migrations_path = directory
    migration._configs_path = directory / ".pyway.conf"
    migration._configs.MIGRATE_DATABASE_MIGRATION_DIR = str(directory)
    commands = migration._cli_controller
    await commands.init()
    await commands.info()
    await commands.migrate()
    await commands.validate()
    await commands.migrate()
    with sqlite3.connect(path) as connection:
        assert connection.execute("SELECT count(*) FROM pyway_migrations").fetchone()[0] == 3
        assert connection.execute("SELECT value FROM revisions WHERE id=1").fetchone()[0] == 0


async def test_outbox_failure_stays_pending(client, monkeypatch, log_files):
    await register(client)
    client.app.configs.MAIL_ENABLED = True

    class BrokenSMTP:
        async def __aenter__(self): return self
        async def __aexit__(self, *args): return False
        async def send_message(self, message): raise OSError("Test SMTP unavailable")

    monkeypatch.setattr(client.app.get_extension(Jobs).mail, "get_client", lambda: BrokenSMTP())
    await client.app.get_extension(Jobs).deliver_mail()
    async with client.app.extensions["blog"].create_session() as session:
        row = await Outbox.query(session).first()
        assert row is not None and row.sent_at is None
    records = await client.app.log_files.read_async()
    failure = next(r for r in records if "remains pending" in r["message"])
    assert failure["level"] == "ERROR"
    assert "Test SMTP unavailable" in failure["exception"]
    assert client.app.log_files.path == log_files


async def test_scheduler_lifespan(tmp_path, monkeypatch):
    path = tmp_path / "scheduler.db"
    monkeypatch.setenv("PATERA_BLOG_DB__DATABASE_URI", "sqlite+aiosqlite:///" + path.as_posix())
    monkeypatch.setenv("PATERA_ENABLE_JOBS", "true")
    TestSchema.migrate(path)
    application = App()
    jobs = application.get_extension(Jobs)
    async with PateraTestClient(application):
        assert jobs.scheduler.running
        assert set(jobs.jobs) == {"publish_due", "deliver_mail"}
    await asyncio.sleep(0)
    assert not jobs.scheduler.running

