from patera import HttpStatus, MediaType, Request, Response
from patera.controller import (
    Controller, Descriptor, RequestBody, after_request, consumes,
    open_api_docs, path, post, produces,
)
from patera.injectable import Inject
from app import App
from app.schemas.greetings import (
    GreetingInput, GreetingOutput, UnsupportedMediaProblem, ValidationProblem,
)
from app.services.greeting_service import GreetingService


@path("/api/v1/submissions", tags=["Submissions"])
class SubmissionApi(Controller[App]):
    greetings: Inject[GreetingService]

    @post("/")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.CREATED)
    @open_api_docs(
        Descriptor(
            HttpStatus.UNPROCESSABLE_ENTITY,
            "Invalid input",
            body=ValidationProblem,
        ),
        Descriptor(
            HttpStatus.UNSUPPORTED_MEDIA_TYPE,
            "Unsupported media type",
            body=UnsupportedMediaProblem,
        ),
    )
    async def submit(
        self, req: Request, data: RequestBody[GreetingInput],
    ) -> Response[GreetingOutput]:
        """Produce a greeting from a validated JSON body."""
        return req.res.json({
            "message": self.greetings.greet(data.name),
        }).status(HttpStatus.CREATED)

    @after_request
    def describe_media_error(self, res: Response) -> None:
        if res.status_code == HttpStatus.UNSUPPORTED_MEDIA_TYPE:
            res.json(UnsupportedMediaProblem.model_validate(res.body))
