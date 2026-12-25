from sqlalchemy.orm import Mapped, mapped_column
from app.models.blog_model import BlogModel


class Revision(BlogModel):
    __tablename__ = "revisions"
    id: Mapped[int] = mapped_column(primary_key=True)
    value: Mapped[int] = mapped_column(default=0)
