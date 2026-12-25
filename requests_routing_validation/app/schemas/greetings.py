from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class GreetingInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True
    )
    name: str = Field(min_length=1, max_length=40)


class GreetingQuery(GreetingInput):
    times: int = Field(1, ge=1, le=3)


class GreetingOutput(BaseModel):
    message: str


class RepeatedGreeting(BaseModel):
    messages: list[str]


class ValidationProblem(BaseModel):
    detail: list[dict[str, Any]]


class MediaTypes(BaseModel):
    expected: str
    received: str | None


class UnsupportedMediaProblem(BaseModel):
    status: str
    message: str
    data: MediaTypes
