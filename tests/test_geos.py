import pytest


pytestmark = pytest.mark.asyncio


async def test_create_list_update_geo(client):
    response = await client.post("/geos", json={"name": "Romania", "country_code": "RO", "language": "ro"})
    assert response.status_code == 201
    geo_id = response.json()["id"]

    response = await client.get("/geos")
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = await client.patch(f"/geos/{geo_id}", json={"name": "Romania Local", "is_active": False})
    assert response.status_code == 200
    assert response.json()["name"] == "Romania Local"
    assert response.json()["is_active"] is False
