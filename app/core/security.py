"""Security and API key verification dependencies."""

from typing import Optional
from fastapi import Header, HTTPException, status
from app.core.config import settings


async def verify_api_token(
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
) -> None:
    """Validate Bearer token or API key if configured in settings."""
    if not settings.API_BEARER_TOKEN:
        # No token configured, public access allowed
        return

    expected_token = settings.API_BEARER_TOKEN.strip()
    provided_token = None

    if authorization:
        parts = authorization.split(" ", 1)
        if len(parts) == 2 and parts[0].lower() == "bearer":
            provided_token = parts[1].strip()
        else:
            provided_token = authorization.strip()
    elif x_api_key:
        provided_token = x_api_key.strip()

    if not provided_token or provided_token != expected_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized: Invalid or missing API authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

