import pytest


pytestmark = pytest.mark.asyncio


async def test_list_reports_and_latest_report(client):
    geo = (await client.post("/geos", json={"name": "Serbia", "country_code": "RS", "language": "sr"})).json()
    run = (await client.post(f"/geos/{geo['id']}/run")).json()

    response = await client.get("/reports")
    assert response.status_code == 200
    assert response.json()[0]["id"] == run["report_id"]

    response = await client.get(f"/geos/{geo['id']}/latest-report")
    assert response.status_code == 200
    assert response.json()["id"] == run["report_id"]
