import pytest


pytestmark = pytest.mark.asyncio


async def test_create_and_list_sources(client):
    geo = (await client.post("/geos", json={"name": "Poland", "country_code": "PL", "language": "pl"})).json()
    response = await client.post(
        f"/geos/{geo['id']}/sources",
        json={"name": "Local RSS", "url": "https://example.com/rss", "source_type": "rss"},
    )
    assert response.status_code == 201
    assert response.json()["geo_id"] == geo["id"]

    response = await client.get(f"/geos/{geo['id']}/sources")
    assert response.status_code == 200
    assert len(response.json()) == 1
