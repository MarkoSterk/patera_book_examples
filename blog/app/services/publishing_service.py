from datetime import datetime
from typing import TYPE_CHECKING
from patera import HttpStatus, Service
from patera.injectable import Inject
from app.exceptions import BlogError
from app.models import Post, User
from app.repositories import Posts
from app.schemas import PostCreateInput, PostInput
from app.utils import BlogTime

if TYPE_CHECKING:
    from app import App


class Publishing(Service["App"]):
    posts: Inject[Posts]

    async def create(self, user: User, data: PostCreateInput) -> Post:
        if await self.posts.exists(slug=data.slug):
            raise BlogError("That slug is already in use", HttpStatus.CONFLICT)
        return await self.posts.create_and_flush(
            **data.model_dump(exclude={"publish_at"}), author_id=user.id,
            **BlogTime.publication_values(data.publish_at),
        )

    async def editable(self, user: User, post_id: int) -> Post:
        post = await self.posts.get(post_id)
        if post is None:
            raise BlogError("Post not found", HttpStatus.NOT_FOUND)
        if user.role not in ("editor", "admin") and post.author_id != user.id:
            raise BlogError("You may only change your own posts", HttpStatus.FORBIDDEN)
        return post

    async def edit(self, user: User, post_id: int, data: PostInput) -> Post:
        post = await self.editable(user, post_id)
        existing = await self.posts.get_one_by(slug=data.slug)
        if existing is not None and existing.id != post.id:
            raise BlogError("That slug is already in use", HttpStatus.CONFLICT)
        for name, value in data.model_dump().items():
            setattr(post, name, value)
        await self.posts.flush()
        return post

    async def publish(self, user: User, post_id: int, publish_at: datetime | None) -> Post:
        if user.role not in ("editor", "admin"):
            raise BlogError("An editor is required", HttpStatus.FORBIDDEN)
        post = await self.editable(user, post_id)
        for name, value in BlogTime.publication_values(publish_at).items():
            setattr(post, name, value)
        await self.posts.flush()
        return post

    async def delete(self, user: User, post_id: int) -> None:
        post = await self.editable(user, post_id)
        await self.posts.delete(post)
        await self.posts.flush()
