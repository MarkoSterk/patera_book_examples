from patera import HttpStatus, MediaType, Request, Response
from patera.controller import Controller, get, path, produces

from app import App


@path("/")
class PublicController(Controller[App]):
    """The application's home page."""

    @get("/")
    @produces(MediaType.TEXT_HTML)
    async def index(self, req: Request) -> Response:
        """Render a greeting for a browser."""
        return (
            await req.res.html(
                "index.html",
                context={
                    "app_name": self.app.configs.APP_NAME,
                    "message": "Hello, World!",
                },
            )
        ).status(HttpStatus.OK)
