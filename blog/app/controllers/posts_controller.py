from typing import TYPE_CHECKING
from patera import HttpStatus, MediaType, Request, Response
from patera.auth import login_required, role_required
from patera.controller import (
    Controller, Descriptor, RequestBody, consumes, delete, get, open_api_docs,
    path, post, produces, put,
)
from patera.database.sql import transactional
from patera.injectable import Inject
from app.extensions import PublicCache
from app.models import Post, Revision
from app.schemas import (
    PostCreateInput, PostInput, PostListResponse, PostResponse, PublishInput,
)
from app.services import AccountService, Publishing

if TYPE_CHECKING:
    from app import App


@path("/api/posts")
class PostsAPI(Controller["App"]):
    publishing: Inject[Publishing]
    accounts: Inject[AccountService]
    cache: Inject[PublicCache]

    @get("/")
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    async def index(self, req: Request) -> Response[PostListResponse]:
        session = Post.get_session()
        revision = await session.get_one(Revision, 1)
        key = f"blog:feed:{revision.value}"
        cached = await self.cache.get(key, req)
        if cached is not None:
            return cached.set_header("X-Cache", "HIT")
        posts = await Post.query(session).filter_by(status="published").order_by(
            Post.id.desc()).limit(20).all()
        res = req.res.json(PostListResponse.model_validate({"posts": posts}))
        await self.cache.set(key, res)
        return res.set_header("X-Cache", "MISS")

    @get("/mine")
    @login_required()
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    @open_api_docs(Descriptor(HttpStatus.UNAUTHORIZED, "Login required"))
    async def mine(self, req: Request) -> Response[PostListResponse]:
        posts = await Post.query().filter_by(author_id=req.user.id).order_by(Post.id.desc()).all()
        return req.res.json(PostListResponse.model_validate({"posts": posts}))

    @post("/")
    @login_required()
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.CREATED)
    @open_api_docs(
        Descriptor(HttpStatus.UNAUTHORIZED, "Login required"),
        Descriptor(HttpStatus.FORBIDDEN, "Missing or invalid CSRF token"),
        Descriptor(HttpStatus.CONFLICT, "Slug already in use"),
        Descriptor(HttpStatus.UNPROCESSABLE_ENTITY, "Invalid post"),
    )
    @transactional
    async def create(
        self, req: Request, data: RequestBody[PostCreateInput],
    ) -> Response[PostResponse]:
        self.accounts.require_csrf(req)
        post = await self.publishing.create(req.user, data)
        return req.res.json(PostResponse.model_validate(post))

    @put("/<int:post_id>")
    @login_required()
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    @open_api_docs(
        Descriptor(HttpStatus.UNAUTHORIZED, "Login required"),
        Descriptor(HttpStatus.FORBIDDEN, "Not your post, or an invalid CSRF token"),
        Descriptor(HttpStatus.NOT_FOUND, "Post not found"),
        Descriptor(HttpStatus.CONFLICT, "Slug already in use"),
        Descriptor(HttpStatus.UNPROCESSABLE_ENTITY, "Invalid post"),
    )
    @transactional
    async def update(
        self, req: Request, post_id: int, data: RequestBody[PostInput],
    ) -> Response[PostResponse]:
        self.accounts.require_csrf(req)
        post = await self.publishing.edit(req.user, post_id, data)
        return req.res.json(PostResponse.model_validate(post))

    @delete("/<int:post_id>")
    @login_required()
    @produces(MediaType.APPLICATION_JSON, HttpStatus.NO_CONTENT)
    @open_api_docs(
        Descriptor(HttpStatus.UNAUTHORIZED, "Login required"),
        Descriptor(HttpStatus.FORBIDDEN, "Not your post, or an invalid CSRF token"),
        Descriptor(HttpStatus.NOT_FOUND, "Post not found"),
    )
    @transactional
    async def remove(self, req: Request, post_id: int) -> Response:
        self.accounts.require_csrf(req)
        await self.publishing.delete(req.user, post_id)
        return req.res.no_content()

    @post("/<int:post_id>/publish")
    @role_required("editor", "admin")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    @open_api_docs(
        Descriptor(HttpStatus.UNAUTHORIZED, "Login required"),
        Descriptor(HttpStatus.FORBIDDEN, "Not an editor, or an invalid CSRF token"),
        Descriptor(HttpStatus.NOT_FOUND, "Post not found"),
        Descriptor(HttpStatus.UNPROCESSABLE_ENTITY, "Invalid publication date"),
    )
    @transactional
    async def publish(
        self, req: Request, post_id: int, data: RequestBody[PublishInput],
    ) -> Response[PostResponse]:
        self.accounts.require_csrf(req)
        post = await self.publishing.publish(req.user, post_id, data.publish_at)
        return req.res.json(PostResponse.model_validate(post))
