from patera import MediaType, Request, Response
from patera.controller import Controller, get, path, produces
from patera.injectable import ConfigVar, Inject

from app import App
from app.services.greeting_service import GreetingService


@path("/api/v1/greetings")
class GreetingApi(Controller[App]):
    greetings: Inject[GreetingService]
    application_name: str = ConfigVar("APP_NAME")

    @get("/")
    @produces(MediaType.APPLICATION_JSON)
    async def hello(self, req: Request) -> Response:
        return req.res.json({
            "message": self.greetings.greet("World"),
            "application": self.application_name,
            "started": self.greetings.started,
        })
