from patera import MediaType, Request, Response
from patera.controller import (
    Controller, RequestBody, consumes, path, post, produces,
)
from patera.injectable import Inject
from app import App
from app.schemas.greetings import GreetingInput, GreetingOutput
from app.services.greeting_service import GreetingService


@path("/api/v1/forms")
class FormApi(Controller[App]):
    greetings: Inject[GreetingService]

    @post("/")
    @consumes(MediaType.APPLICATION_X_WWW_FORM_URLENCODED)
    @produces(MediaType.APPLICATION_JSON)
    async def submit(
        self, req: Request, data: RequestBody[GreetingInput],
    ) -> Response:
        return req.res.json(GreetingOutput(
            message=self.greetings.greet(data.name)
        ))
