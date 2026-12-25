from typing import TYPE_CHECKING
from sqlalchemy import select
from patera import HttpStatus, Service
from patera.injectable import Inject
from app.exceptions import BlogError
from app.models import Comment, Post, User
from app.repositories import Comments, Posts
from app.schemas import CommentInput, CommentListResponse, CommentResponse

if TYPE_CHECKING:
    from app import App


class CommentService(Service["App"]):
    comments: Inject[Comments]
    posts: Inject[Posts]

    async def public_post(self, post_id: int) -> Post:
        post = await self.posts.get(post_id)
        if post is None or post.status != "published":
            raise BlogError("Post not found", HttpStatus.NOT_FOUND)
        return post

    async def latest(self, post_id: int) -> CommentListResponse:
        await self.public_post(post_id)
        rows = await self.comments.session.execute(
            select(Comment, User.username).join(User, User.id == Comment.author_id)
            .where(Comment.post_id == post_id).order_by(Comment.id.desc()).limit(50)
        )
        return CommentListResponse(comments=[
            self._response(comment, username) for comment, username in reversed(rows.all())
        ])

    async def create(self, user: User, post_id: int, data: CommentInput) -> CommentResponse:
        post = await self.public_post(post_id)
        comment = await self.comments.create_and_flush(
            post_id=post.id, author_id=user.id, body=data.body,
        )
        return self._response(comment, user.username)

    @staticmethod
    def _response(comment: Comment, username: str) -> CommentResponse:
        return CommentResponse(
            id=comment.id, post_id=comment.post_id, author_id=comment.author_id,
            author=username, body=comment.body, created_at=comment.created_at,
        )
