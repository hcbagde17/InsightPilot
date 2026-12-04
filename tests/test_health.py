from fastapi.testclient import TestClient

from insightpilot.main import app


client = TestClient(app)


def test_liveness_endpoint():
    response = client.get("/v1/health/live")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "Ok"
    assert data["service"] == "InsightPilot API"
    assert data["environment"] == "local"


def test_openapi_documentation():
    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert "/v1/health/live" in schema["paths"]
