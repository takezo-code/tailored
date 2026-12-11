from fastapi.testclient import TestClient


def test_health_reports_up(client: TestClient) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "UP"}


def test_unknown_api_route_is_not_found(client: TestClient) -> None:
    assert client.get("/api/unknown").status_code == 404
