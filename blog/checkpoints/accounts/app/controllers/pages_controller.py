from typing import TYPE_CHECKING
from patera import HttpStatus, MediaType, Request, Response
from patera.auth import login_required
from patera.controller import Controller, Descriptor, get, open_api_docs, path, produces
from app.models import Post
from app.schemas import HealthResponse

if TYPE_CHECKING:
    from app import App


@path("/")
class Pages(Controller["App"]):
    @get("/")
    @produces(MediaType.TEXT_HTML, HttpStatus.OK)
    async def index(self, req: Request) -> Response:
        posts = await Post.query().filter_by(status="published").order_by(
            Post.id.desc()).limit(20).all()
        return await req.res.html("index.html", {"posts": posts})

    @get("/posts/<string:slug>")
    @produces(MediaType.TEXT_HTML, HttpStatus.OK)
    @open_api_docs(Descriptor(HttpStatus.NOT_FOUND, "No published post has this slug"))
    async def post(self, req: Request, slug: str) -> Response:
        post = await Post.query().filter_by(slug=slug, status="published").one_or_none()
        if post is None:
            return req.res.problem(
                "Post not found", "No published post has this slug",
                HttpStatus.NOT_FOUND,
            )
        return await req.res.html("post.html", {"post": post})

    @get("/account")
    @produces(MediaType.TEXT_HTML, HttpStatus.OK)
    async def account(self, req: Request) -> Response:
        return await req.res.html("account.html")

    @get("/write")
    @login_required()
    @produces(MediaType.TEXT_HTML, HttpStatus.OK)
    @open_api_docs(Descriptor(HttpStatus.UNAUTHORIZED, "Login required"))
    async def write(self, req: Request) -> Response:
        return await req.res.html("write.html", {"user": req.user})

    @get("/health")
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    async def health(self, req: Request) -> Response[HealthResponse]:
        await Post.query().limit(1).all()
        return req.res.json(HealthResponse(status="ok"))
