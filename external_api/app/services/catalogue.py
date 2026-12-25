from pydantic import BaseModel
from patera import HttpMethod, MediaType
from patera.apiinterface import (
    ApiInterface, service, resource, method, produces, timeout,
)
from patera.apiinterface import consumes


class Item(BaseModel):
    id: int
    title: str


class ItemInput(BaseModel):
    title: str


@service("CATALOGUE_URL")
@produces(MediaType.APPLICATION_JSON)
@timeout(5)
class Catalogue(ApiInterface):
    @resource("/items/<item_id>")
    @method(HttpMethod.GET)
    async def item(self, item_id: int) -> Item:
        pass

    @resource("/items")
    @method(HttpMethod.POST)
    @consumes(MediaType.APPLICATION_JSON)
    async def create(self, body: ItemInput) -> Item:
        pass
