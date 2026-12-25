from patera import MediaType, Request, Response
from patera.controller import (
    Controller, RequestBody, consumes, path, post, produces,
)
from app import App
from app.schemas.uploads import UploadInput


@path("/api/v1/uploads")
class UploadApi(Controller[App]):
    @post("/")
    @consumes(MediaType.MULTIPART_FORM_DATA)
    @produces(MediaType.APPLICATION_JSON)
    async def inspect_upload(
        self, req: Request, data: RequestBody[UploadInput],
    ) -> Response:
        return req.res.json({
            "title": data.title,
            "filename": data.attachment.filename,
            "size": data.attachment.size,
        })
