from typing import TYPE_CHECKING
from patera import HttpStatus, MediaType, Request, Response
from patera.controller import Controller, get, path, produces
from app.models import Post
from app.schemas import PostListResponse

if TYPE_CHECKING:
    from app import App


@path("/api/posts")
class PostsAPI(Controller["App"]):
    @get("/")
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    async def index(self, req: Request) -> Response[PostListResponse]:
        posts = await Post.query().filter_by(status="published").order_by(
            Post.id.desc()).limit(20).all()
        return req.res.json(PostListResponse.model_validate({"posts": posts}))
