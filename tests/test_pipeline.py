import pytest


pytestmark = pytest.mark.asyncio


async def test_mock_pipeline_creates_report_and_entities(client):
    geo = (await client.post("/geos", json={"name": "Hungary", "country_code": "HU", "language": "hu"})).json()
    response = await client.post(f"/geos/{geo['id']}/run")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["report_id"] > 0
    assert data["info_reasons_count"] >= 10
    assert data["angles_count"] >= 20
    assert data["headlines_count"] >= 30

    report = await client.get(f"/reports/{data['report_id']}")
    assert report.status_code == 200
    markdown = report.json()["markdown_content"]
    assert "## 2. Сырые инфоповоды" in markdown
    assert "## 5. Рекомендации к тесту" in markdown
