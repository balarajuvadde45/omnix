"""Smoke tests for the app.main entrypoint used by uvicorn."""

from fastapi.testclient import TestClient

from app.main import app


def test_app_main_status():
    client = TestClient(app)
    response = client.get("/status")

    assert response.status_code == 200
    assert response.json()["status"] == "operational"
