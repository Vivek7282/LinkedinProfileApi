"""Integration tests for FastAPI endpoints."""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.api.deps import get_linkedin_client
from app.client.exceptions import LinkedInAuthError, ProfileNotFoundError
from app.client.linkedin import LinkedInClient
from app.core.config import settings
from app.main import app
from app.schemas.profile import ProfileData


@pytest.fixture
def client_fixture():
    """FastAPI TestClient fixture."""
    return TestClient(app)


def test_health_check_endpoint(client_fixture):
    """Verify GET /api/v1/health returns 200 OK."""
    response = client_fixture.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"
    assert "authenticated" in data


def test_get_profile_success(client_fixture, mock_voyager_profile_view_payload):
    """Verify GET /api/v1/profile returns structured ProfileResponse."""
    mock_client = LinkedInClient(li_at="mock_token", jsessionid="ajax:123")
    
    mock_profile_data = ProfileData(
        vanity_name="williamhgates",
        profile_url="https://www.linkedin.com/in/williamhgates",
        first_name="Bill",
        last_name="Gates",
        full_name="Bill Gates",
        headline="Co-chair, Bill & Melinda Gates Foundation",
    )

    with patch.object(mock_client, "get_profile", new_callable=AsyncMock) as mock_get_profile:
        mock_get_profile.return_value = mock_profile_data
        app.dependency_overrides[get_linkedin_client] = lambda: mock_client

        response = client_fixture.get("/api/v1/profile?url=https://www.linkedin.com/in/williamhgates")
        assert response.status_code == 200
        json_data = response.json()
        assert json_data["success"] is True
        assert json_data["data"]["vanity_name"] == "williamhgates"
        assert json_data["data"]["full_name"] == "Bill Gates"

        app.dependency_overrides.clear()


def test_post_profile_success(client_fixture):
    """Verify POST /api/v1/profile returns structured ProfileResponse."""
    mock_client = LinkedInClient(li_at="mock_token", jsessionid="ajax:123")
    
    mock_profile_data = ProfileData(
        vanity_name="satyanadella",
        profile_url="https://www.linkedin.com/in/satyanadella",
        first_name="Satya",
        last_name="Nadella",
        full_name="Satya Nadella",
        headline="Chairman and CEO at Microsoft",
    )

    with patch.object(mock_client, "get_profile", new_callable=AsyncMock) as mock_get_profile:
        mock_get_profile.return_value = mock_profile_data
        app.dependency_overrides[get_linkedin_client] = lambda: mock_client

        response = client_fixture.post(
            "/api/v1/profile",
            json={"url": "https://www.linkedin.com/in/satyanadella"}
        )
        assert response.status_code == 200
        json_data = response.json()
        assert json_data["success"] is True
        assert json_data["data"]["vanity_name"] == "satyanadella"
        assert json_data["data"]["headline"] == "Chairman and CEO at Microsoft"

        app.dependency_overrides.clear()


def test_get_profile_missing_param(client_fixture):
    """Verify GET /api/v1/profile without url query parameter returns 422."""
    response = client_fixture.get("/api/v1/profile")
    assert response.status_code == 422
    data = response.json()
    assert data["success"] is False
    assert data["error_code"] == "VALIDATION_ERROR"


def test_get_profile_not_found(client_fixture):
    """Verify GET /api/v1/profile for missing profile returns 404."""
    mock_client = LinkedInClient(li_at="mock_token", jsessionid="ajax:123")

    with patch.object(mock_client, "get_profile", new_callable=AsyncMock) as mock_get_profile:
        mock_get_profile.side_effect = ProfileNotFoundError("unknown_user")
        app.dependency_overrides[get_linkedin_client] = lambda: mock_client

        response = client_fixture.get("/api/v1/profile?url=unknown_user")
        assert response.status_code == 404
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "PROFILE_NOT_FOUND"

        app.dependency_overrides.clear()


def test_get_profile_unauthenticated(client_fixture):
    """Verify GET /api/v1/profile when session is invalid returns 401."""
    mock_client = LinkedInClient(li_at="", jsessionid="")

    with patch.object(mock_client, "get_profile", new_callable=AsyncMock) as mock_get_profile:
        mock_get_profile.side_effect = LinkedInAuthError()
        app.dependency_overrides[get_linkedin_client] = lambda: mock_client

        response = client_fixture.get("/api/v1/profile?url=williamhgates")
        assert response.status_code == 401
        data = response.json()
        assert data["success"] is False
        assert data["error_code"] == "AUTHENTICATION_FAILED"

        app.dependency_overrides.clear()


def test_byoc_headers(client_fixture):
    """Verify passing custom credentials via X-LinkedIn-Li-At header."""
    mock_profile_data = ProfileData(
        vanity_name="customuser",
        profile_url="https://www.linkedin.com/in/customuser",
        full_name="Custom User",
    )

    with patch.object(LinkedInClient, "get_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_profile_data
        response = client_fixture.get(
            "/api/v1/profile?url=customuser",
            headers={
                "X-LinkedIn-Li-At": "custom_user_li_at",
                "X-LinkedIn-JSessionId": "ajax:9999",
            },
        )
        assert response.status_code == 200
        assert response.json()["data"]["vanity_name"] == "customuser"


def test_byoc_post_body(client_fixture):
    """Verify passing custom credentials via JSON POST body."""
    mock_profile_data = ProfileData(
        vanity_name="customuser2",
        profile_url="https://www.linkedin.com/in/customuser2",
        full_name="Custom User 2",
    )

    with patch.object(LinkedInClient, "get_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_profile_data
        response = client_fixture.post(
            "/api/v1/profile",
            json={
                "url": "customuser2",
                "li_at": "custom_body_li_at",
                "jsessionid": "ajax:8888",
            },
        )
        assert response.status_code == 200
        assert response.json()["data"]["vanity_name"] == "customuser2"

