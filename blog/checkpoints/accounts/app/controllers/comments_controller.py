from typing import TYPE_CHECKING
from patera import HttpStatus, MediaType, Request, Response
from patera.auth import login_required
from patera.controller import (
    Controller, Descriptor, RequestBody, consumes, get, open_api_docs, path,
    post, produces,
)
from patera.database.sql import transactional
from patera.injectable import Inject
from app.schemas import CommentInput, CommentListResponse, CommentResponse
from app.services import AccountService, CommentService

if TYPE_CHECKING:
    from app import App


@path("/api/posts/<int:post_id>/comments")
class CommentsAPI(Controller["App"]):
    comments: Inject[CommentService]  # Injected comment service.
    accounts: Inject[AccountService]

    @get("/")
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    @open_api_docs(Descriptor(HttpStatus.NOT_FOUND, "Post missing or not public"))
    async def index(self, req: Request, post_id: int) -> Response[CommentListResponse]:
        return req.res.json(await self.comments.latest(post_id))

    @post("/")
    @login_required()
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.CREATED)
    @open_api_docs(
        Descriptor(HttpStatus.UNAUTHORIZED, "Login required"),
        Descriptor(HttpStatus.FORBIDDEN, "Missing or invalid CSRF token"),
        Descriptor(HttpStatus.NOT_FOUND, "Post missing or not public"),
        Descriptor(HttpStatus.UNPROCESSABLE_ENTITY, "Invalid comment"),
    )
    @transactional
    async def create(
        self, req: Request, post_id: int, data: RequestBody[CommentInput],
    ) -> Response[CommentResponse]:
        self.accounts.require_csrf(req)
        return req.res.json(await self.comments.create(req.user, post_id, data))
