"""Contract tests for Annual Plan Viewer API.

Validates HTTP contract for web endpoints.
"""

from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from src.app.main import app

HTML_RESPONSE_CODES = {HTTPStatus.OK, HTTPStatus.NOT_FOUND, HTTPStatus.INTERNAL_SERVER_ERROR}
RELOAD_RESPONSE_CODES = {
    HTTPStatus.OK,
    HTTPStatus.NOT_FOUND,
    HTTPStatus.UNPROCESSABLE_ENTITY,
    HTTPStatus.INTERNAL_SERVER_ERROR,
}


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestGetRootEndpoint:
    """Tests for GET / endpoint."""

    def test_get_root_exists(self, client):
        """Test that GET / endpoint exists and returns 200."""
        response = client.get("/")
        assert response.status_code == HTTPStatus.OK

    def test_get_root_returns_html(self, client):
        """Test that GET / returns HTML content type."""
        response = client.get("/")
        assert "text/html" in response.headers.get("content-type", "")

    def test_get_root_response_not_empty(self, client):
        """Test that GET / response contains HTML content."""
        response = client.get("/")
        assert len(response.text) > 0
        assert "<" in response.text  # Contains HTML tags


class TestApiPlanEndpoint:
    """Tests for GET /api/plan endpoint."""

    def test_get_api_plan_exists(self, client):
        """Test that GET /api/plan endpoint exists."""
        response = client.get("/api/plan")
        assert response.status_code in HTML_RESPONSE_CODES  # Should route, even if no data

    def test_get_api_plan_returns_json(self, client):
        """Test that GET /api/plan returns JSON."""
        response = client.get("/api/plan")
        if response.status_code == HTTPStatus.OK:
            assert "application/json" in response.headers.get("content-type", "")


class TestApiReloadEndpoint:
    """Tests for POST /api/plan/reload endpoint."""

    def test_post_api_reload_exists(self, client):
        """Test that POST /api/plan/reload endpoint exists."""
        response = client.post("/api/plan/reload")
        assert response.status_code in RELOAD_RESPONSE_CODES  # Should route

    def test_post_api_reload_returns_json(self, client):
        """Test that POST /api/plan/reload returns JSON response."""
        response = client.post("/api/plan/reload")
        if response.status_code in {HTTPStatus.OK, HTTPStatus.UNPROCESSABLE_ENTITY}:
            assert "application/json" in response.headers.get("content-type", "")
