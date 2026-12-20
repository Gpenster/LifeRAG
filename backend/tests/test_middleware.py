import json
import logging
from uuid import UUID

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.logging import JsonFormatter
from app.core.middleware import request_logging_middleware
from app.main import app


def test_request_id_header():
    with TestClient(app) as client:
        response = client.get("/api/health")

    request_id = response.headers["X-Request-ID"]

    assert UUID(request_id).version == 4


def test_request_ids_are_unique():
    with TestClient(app) as client:
        first = client.get("/api/health")
        second = client.get("/api/health")

    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_unknown_endpoint_has_request_id():
    with TestClient(app) as client:
        response = client.get("/api/unknown")

    assert response.status_code == 404
    assert "X-Request-ID" in response.headers


def test_structured_log_format():
    formatter = JsonFormatter()

    record = logging.LogRecord(
        name="liferag",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="http_request",
        args=(),
        exc_info=None,
    )

    record.request_id = "test-request"
    record.duration_ms = 12.5
    record.status_code = 200

    result = json.loads(formatter.format(record))

    assert result["event"] == "http_request"
    assert result["level"] == "INFO"
    assert result["request_id"] == "test-request"
    assert result["duration_ms"] == 12.5
    assert result["status_code"] == 200
    assert "timestamp" in result


def test_unexpected_exception_returns_safe_response():
    test_app = FastAPI()

    test_app.middleware("http")(request_logging_middleware)

    @test_app.get("/failure")
    async def failure():
        raise RuntimeError("Sensitive internal error")

    with TestClient(test_app) as client:
        response = client.get("/failure")

    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error"
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
    assert "Sensitive internal error" not in response.text
