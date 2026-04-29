"""API contract tests for the main Omnix FastAPI app."""

from fastapi.testclient import TestClient

from main import app


def test_health_check():
    """Health endpoint returns stable machine-readable status."""
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert "timestamp" in body
    assert "version" in body


def test_readiness_check():
    """Readiness endpoint reports database connectivity."""
    client = TestClient(app)
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["ready"] is True


def test_agent_status_contract():
    """Agent status endpoint returns status metadata."""
    client = TestClient(app)
    response = client.get("/api/agent/status")

    assert response.status_code == 200
    body = response.json()
    assert "status" in body
    assert "version" in body


def test_list_tools_contract():
    """Agent tools endpoint returns a list payload."""
    client = TestClient(app)
    response = client.get("/api/agent/tools")

    assert response.status_code == 200
    body = response.json()
    assert "tools" in body
    assert isinstance(body["tools"], list)
