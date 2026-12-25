from patera import MediaType, Request, Response
from patera.controller import (
    Controller, RequestBody, consumes, path, post, produces,
)
from patera.injectable import Inject
from app import App
from app.schemas.greetings import GreetingInput, RepeatedGreeting
from app.services.greeting_service import GreetingService


@path("/api/v1/batches", tags=["Submissions"])
class BatchApi(Controller[App]):
    greetings: Inject[GreetingService]

    @post("/")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON)
    async def submit(
        self, req: Request, data: RequestBody[list[GreetingInput]],
    ) -> Response[RepeatedGreeting]:
        """Greet every name in a JSON array."""
        return req.res.json({
            "messages": [self.greetings.greet(item.name) for item in data],
        })
