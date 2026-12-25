from pydantic import EmailStr, Field
from app.schemas.input import Input


class LoginInput(Input):
    email: EmailStr
    password: str = Field(max_length=256)
    rememberMe: bool = False  # Bundled Admin form compatibility; no lifetime extension.
