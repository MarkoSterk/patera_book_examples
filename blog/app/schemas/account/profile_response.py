from pydantic import BaseModel


class ProfileResponse(BaseModel):
    id: int
    username: str
    role: str
    csrf: str
