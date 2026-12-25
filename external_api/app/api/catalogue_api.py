from patera import HttpStatus, MediaType, Request, Response
from patera.apiinterface import ApiInterfaceResponseError
from patera.controller import Controller, RequestBody, consumes, get, path, post
from patera.injectable import Inject

from app import App
from app.services.catalogue import Catalogue, ItemInput


@path("/")
class CatalogueApi(Controller[App]):
    catalogue: Inject[Catalogue]

    @get("/catalogue/<int:item_id>")
    async def item(self, req: Request, item_id: int) -> Response:
        try:
            item = await self.catalogue.item(item_id)
        except ApiInterfaceResponseError as error:
            if error.status_code == HttpStatus.NOT_FOUND:
                return req.res.json({"message": "No such item"}).status(
                    HttpStatus.NOT_FOUND
                )
            raise
        return req.res.json(item)

    @post("/catalogue")
    @consumes(MediaType.APPLICATION_JSON)
    async def create(
        self, req: Request, data: RequestBody[ItemInput],
    ) -> Response:
        item = await self.catalogue.create(data)
        return req.res.json(item).status(HttpStatus.CREATED)
