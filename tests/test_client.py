"""Unit tests for LinkedInClient, headers generator, and URL extractors."""

import pytest
import httpx
from unittest.mock import AsyncMock, patch, MagicMock
from app.client.exceptions import (
    InvalidURLError,
    LinkedInAuthError,
    LinkedInChallengeError,
    LinkedInRateLimitError,
    ProfileNotFoundError,
)
from app.client.headers import build_voyager_headers, extract_csrf_token
from app.client.linkedin import LinkedInClient
from app.schemas.request import extract_vanity_name


def test_extract_vanity_name_variations():
    """Test vanity slug extraction across various URL and username formats."""
    # Standard profile URLs
    assert extract_vanity_name("https://www.linkedin.com/in/williamhgates") == "williamhgates"
    assert extract_vanity_name("https://www.linkedin.com/in/williamhgates/") == "williamhgates"
    assert extract_vanity_name("http://linkedin.com/in/satyanadella") == "satyanadella"
    
    # URLs with query parameters & fragments
    assert extract_vanity_name("https://www.linkedin.com/in/jeff-bezos?miniProfileUrn=urn%3Ali%3Afs_miniProfile%3A123") == "jeff-bezos"
    assert extract_vanity_name("https://www.linkedin.com/in/elon-musk#experience") == "elon-musk"
    
    # Path formats
    assert extract_vanity_name("in/sundarpichai") == "sundarpichai"
    assert extract_vanity_name("/in/sundarpichai/") == "sundarpichai"

    # Plain username
    assert extract_vanity_name("tim-cook") == "tim-cook"


def test_extract_vanity_name_invalid():
    """Verify invalid strings raise ValueError."""
    with pytest.raises(ValueError):
        extract_vanity_name("")
    
    with pytest.raises(ValueError):
        extract_vanity_name("   ")


def test_extract_csrf_token():
    """Test CSRF token extraction and formatting."""
    assert extract_csrf_token('ajax:1234567890123456789') == 'ajax:1234567890123456789'
    assert extract_csrf_token('"ajax:1234567890123456789"') == 'ajax:1234567890123456789'
    assert extract_csrf_token('1234567890123456789') == 'ajax:1234567890123456789'
    
    # Random fallback
    random_csrf = extract_csrf_token(None)
    assert random_csrf.startswith("ajax:")
    assert len(random_csrf) > 10


def test_build_voyager_headers():
    """Verify generated headers contain required LinkedIn protocol and auth headers."""
    headers = build_voyager_headers(li_at="test_li_at_token", jsessionid="ajax:test_session_id")
    
    assert "User-Agent" in headers
    assert headers["X-RestLi-Protocol-Version"] == "2.0.0"
    assert headers["Csrf-Token"] == "ajax:test_session_id"
    assert "li_at=test_li_at_token" in headers["Cookie"]
    assert 'JSESSIONID="ajax:test_session_id"' in headers["Cookie"]


@pytest.mark.asyncio
async def test_client_missing_credentials():
    """Verify calling get_profile without credentials raises LinkedInAuthError."""
    client = LinkedInClient(li_at="", jsessionid="")
    with pytest.raises(LinkedInAuthError):
        await client.get_profile("https://www.linkedin.com/in/testuser")


@pytest.mark.asyncio
async def test_client_invalid_url():
    """Verify invalid URL parameter raises InvalidURLError."""
    client = LinkedInClient(li_at="some_token", jsessionid="ajax:123")
    with pytest.raises(InvalidURLError):
        await client.get_profile("")


@pytest.mark.asyncio
async def test_client_handles_404_not_found():
    """Verify 404 response raises ProfileNotFoundError."""
    client = LinkedInClient(li_at="valid_token", jsessionid="ajax:123")

    mock_resp = MagicMock()
    mock_resp.status_code = 404

    with patch.object(httpx.AsyncClient, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_resp
        with pytest.raises(ProfileNotFoundError):
            await client.get_profile("nonexistent-user-123456")


@pytest.mark.asyncio
async def test_client_handles_challenge_error():
    """Verify checkpoint / captcha challenge raises LinkedInChallengeError."""
    client = LinkedInClient(li_at="valid_token", jsessionid="ajax:123")

    mock_resp = MagicMock()
    mock_resp.status_code = 403
    mock_resp.text = "Please complete security checkpoint verification challenge"

    with patch.object(httpx.AsyncClient, "get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = mock_resp
        with pytest.raises(LinkedInChallengeError):
            await client.get_profile("some-user")

