from patera import MediaType, Request, Response
from patera.controller import (
    Controller, QueryParams, after_request, get, path, produces,
)
from patera.injectable import Inject
from app import App
from app.schemas.greetings import GreetingQuery, RepeatedGreeting
from app.services.greeting_service import GreetingService


@path("/api/v1/requests", alias="requests", tags=["Requests"])
class RequestApi(Controller[App]):
    greetings: Inject[GreetingService]

    @get("/<int:count>/<name>")
    @produces(MediaType.APPLICATION_JSON)
    async def repeat(self, req: Request, count: int,
                     name: str) -> Response[RepeatedGreeting]:
        data = req.validate(
            GreetingQuery, {"name": name, "times": count}
        )
        messages = [self.greetings.greet(data.name)] * data.times
        return req.res.json({"messages": messages})

    @get("/search")
    @produces(MediaType.APPLICATION_JSON)
    async def search(
        self, req: Request, data: QueryParams[GreetingQuery],
    ) -> Response[RepeatedGreeting]:
        messages = [self.greetings.greet(data.name)] * data.times
        return req.res.json({"messages": messages})

    @after_request
    def mark_response(self, res: Response) -> None:
        res.set_header("X-Example", "request-controller")
