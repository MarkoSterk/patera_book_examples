from uuid import UUID
from pydantic import BaseModel, Field


class ClientHeaders(BaseModel):
    user_agent: str = "unknown"
    request_id: UUID | None = Field(default=None, alias="X-Request-ID")
    accept_language: list[str] = []


class Preferences(BaseModel):
    theme: str = Field(default="light", pattern="^(light|dark)$")
