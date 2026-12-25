from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from app.models.blog_model import BlogModel


class User(BlogModel):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    username: Mapped[str] = mapped_column(String(40))
    password_hash: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(20), default="reader")
