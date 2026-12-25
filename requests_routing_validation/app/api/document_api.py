from patera import MediaType, Request, Response
from patera.controller import (
    Controller, Files, RequestBody, consumes, path, post, produces,
)
from app import App
from app.schemas.documents import DocumentFiles, DocumentForm


@path("/api/v1/documents")
class DocumentApi(Controller[App]):
    @post("/")
    @consumes(MediaType.MULTIPART_FORM_DATA)
    @produces(MediaType.APPLICATION_JSON)
    async def upload(
        self, req: Request,
        data: RequestBody[DocumentForm],
        files: Files[DocumentFiles],
    ) -> Response:
        return req.res.json({
            "title": data.title,
            "document": files.document.filename,
            "images": [image.filename for image in files.images],
        })
