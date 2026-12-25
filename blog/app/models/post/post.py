from datetime import datetime
from typing import Any
from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from patera.ctx import current_request
from patera.database.sql.declarative_base import ModelMeta
from app.models.blog_model import BlogModel
from app.schemas import PostCreateInput, PostInput
from app.utils import BlogTime


class Post(BlogModel):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(200))
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    body: Mapped[str] = mapped_column(Text)
    tags: Mapped[str] = mapped_column(String(200), default="")
    status: Mapped[str] = mapped_column(String(20), default="draft")
    publish_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=BlogTime.utc_now)

    # Patera's documented form; ty wants an assignment here.
    class Meta(ModelMeta):  # ty: ignore[incompatible-attribute-override]
        expose_in_admin = True
        exclude_from_create_form = ["id", "author_id", "status", "publish_at", "created_at"]
        exclude_from_update_form = ["id", "author_id", "status", "publish_at", "created_at"]
        exclude_from_table = ["body"]
        custom_labels = {"title": "Post title", "body": "Plain-text body"}
        create_validation_schema = PostCreateInput
        update_validation_schema = PostInput
        order_table_by = ["-id"]

    async def admin_create(self, new_data: dict[str, Any]) -> None:
        data = PostCreateInput.model_validate(new_data)
        values = data.model_dump(exclude={"publish_at"})
        values.update(BlogTime.publication_values(data.publish_at))
        await super().admin_create(values)
        self.author_id = current_request.user.id
        self.created_at = BlogTime.utc_now()

    async def admin_update(self, new_data: dict[str, Any]) -> None:
        await super().admin_update(PostInput.model_validate(new_data).model_dump())
