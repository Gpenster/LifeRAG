from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_success():
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_returns_json():
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.headers["content-type"].startswith("application/json")


def test_health_rejects_post_requests():
    with TestClient(app) as client:
        response = client.post("/api/health")

    assert response.status_code == 405
