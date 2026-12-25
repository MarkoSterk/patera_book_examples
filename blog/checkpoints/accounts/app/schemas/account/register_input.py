from pydantic import EmailStr, Field
from app.schemas.input import Input


class RegisterInput(Input):
    email: EmailStr
    username: str = Field(min_length=2, max_length=40)
    # Hashing counts every character; the maximum only bounds the work per request.
    password: str = Field(min_length=12, max_length=256)
