import platform
import sys
from typing import TYPE_CHECKING

import pydantic_core
from pydantic import BaseModel

from patera import MediaType, Request, Response
from patera.controller import Controller, get, path, produces

if TYPE_CHECKING:
    from app import App  # noqa: F401 - used in quoted generic bases


class Hello(BaseModel):
    message: str
    platform: str
    python: str
    pydantic_core: str


@path("/api/hello")
class HelloApi(Controller["App"]):
    @get("/")
    @produces(MediaType.APPLICATION_JSON)
    async def hello(self, req: Request) -> Response:
        return req.res.json(
            Hello(
                message="Hello from Patera!",
                platform=sys.platform,
                python=platform.python_version(),
                pydantic_core=pydantic_core.__version__,
            )
        )
