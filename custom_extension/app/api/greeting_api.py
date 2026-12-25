from patera import HttpStatus, MediaType, Request, Response
from patera.controller import Controller, get, path, produces

from app import App


@path("/api/v1/greetings")
class GreetingApi(Controller[App]):
    """A small greeting API."""

    @get("/")
    @produces(MediaType.APPLICATION_JSON)
    async def hello(self, req: Request) -> Response:
        """Return the default greeting."""
        return req.res.json({"message": "Hello, World!"}).status(
            HttpStatus.OK
        )
