from pydantic import BaseModel


class LoginResponse(BaseModel):
    id: int
    csrf: str
