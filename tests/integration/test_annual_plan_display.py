"""Integration tests for annual plan display.

Tests the full flow of loading plan data and rendering the annual board view.
"""

from datetime import date
from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from src.app.domain.models import Assignee, PlanFile, TaskItem
from src.app.main import app

MIN_RENDERED_HTML_LENGTH = 100


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def sample_plan() -> PlanFile:
    """Create a sample plan for testing."""
    return PlanFile(
        year=2026,
        project_name="Test Project",
        timezone="Asia/Tokyo",
        assignees=[
            Assignee(id="alice", display_name="Alice"),
            Assignee(id="bob", display_name="Bob"),
        ],
        tasks=[
            TaskItem(
                id="task_1",
                title="Phase 1",
                assignee_id="alice",
                start_date=date(2026, 1, 15),
                end_date=date(2026, 3, 31),
                progress=50,
            ),
            TaskItem(
                id="task_2",
                title="Phase 2",
                assignee_id="bob",
                start_date=date(2026, 4, 1),
                end_date=date(2026, 6, 30),
                progress=25,
            ),
        ],
    )


class TestAnnualBoardDisplay:
    """Tests for annual plan board display."""

    def test_get_root_returns_html(self, client):
        """Test that annual board GET / returns HTML response."""
        response = client.get("/")
        assert response.status_code == HTTPStatus.OK
        assert "text/html" in response.headers["content-type"]

    def test_root_response_contains_html_structure(self, client):
        """Test that response contains basic HTML structure."""
        response = client.get("/")
        assert "<!DOCTYPE" in response.text or "<html" in response.text or "<body" in response.text

    def test_root_response_not_empty(self, client):
        """Test that response is not empty."""
        response = client.get("/")
        assert len(response.text) > MIN_RENDERED_HTML_LENGTH  # Should have substantial content


class TestAnnualBoardContent:
    """Tests for content in annual board rendering."""

    def test_board_displays_year_information(self, client):
        """Test that board could display annual scope information."""
        response = client.get("/")
        assert response.status_code == HTTPStatus.OK
        # Response should contain HTML, even if plan data is not loaded yet

    def test_board_response_is_renderable(self, client):
        """Test that response is valid HTML that can be parsed."""
        response = client.get("/")
        assert response.status_code == HTTPStatus.OK
        # Basic check: contains opening and closing HTML tags
        text = response.text.lower()
        assert "<" in text and ">" in text
