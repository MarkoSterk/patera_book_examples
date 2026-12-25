import json

import pytest
from pydantic import ValidationError
from patera import HttpStatus
from patera.apiinterface import ApiInterfaceResponseError
from patera.testing import PateraTestClient

from app import App
from app.services.catalogue import Catalogue, Item, ItemInput


async def test_item_is_requested_and_validated(remote):
    async with PateraTestClient(App()) as client:
        response = await client.get("/catalogue/7")
    assert response.json() == {"id": 7, "title": "A notebook"}
    assert remote[0].method == "GET"
    assert str(remote[0].url) == "https://catalogue.invalid/items/7"


async def test_missing_item_has_a_local_answer():
    async with PateraTestClient(App()) as client:
        response = await client.get("/catalogue/42")
    assert response.status_code == HttpStatus.NOT_FOUND
    assert response.json() == {"message": "No such item"}


async def test_create_sends_the_model_as_json(remote):
    async with PateraTestClient(App()) as client:
        response = await client.post("/catalogue", json={"title": "A pen"})
    assert response.status_code == HttpStatus.CREATED
    assert json.loads(remote[0].content) == {"title": "A pen"}


async def test_interface_outside_a_request():
    catalogue = App().get_extension(Catalogue)
    created = await catalogue.create(ItemInput(title="A notebook"))
    assert created == Item(id=8, title="A notebook")
    with pytest.raises(ApiInterfaceResponseError):
        await catalogue.item(42)
    with pytest.raises(ValidationError):
        await catalogue.item(9)
