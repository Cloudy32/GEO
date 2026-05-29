import pytest


pytestmark = pytest.mark.asyncio


async def test_create_and_list_feedback(client):
    geo = (await client.post("/geos", json={"name": "Bulgaria", "country_code": "BG", "language": "bg"})).json()
    run = (await client.post(f"/geos/{geo['id']}/run")).json()
    report = (await client.get(f"/reports/{run['report_id']}")).json()
    first_angle_marker = "### 1. "
    assert first_angle_marker in report["markdown_content"]

    response = await client.post(
        f"/reports/{run['report_id']}/feedback",
        json={"angle_id": 1, "status": "worked", "comment": "Сработала связка с экономией", "result_metric": 1.7},
    )
    assert response.status_code == 201
    assert response.json()["status"] == "worked"

    response = await client.get(f"/reports/{run['report_id']}/feedback")
    assert response.status_code == 200
    assert len(response.json()) == 1
