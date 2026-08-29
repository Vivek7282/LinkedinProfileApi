"""FastAPI dependencies."""

from typing import AsyncGenerator, Optional
from app.client.linkedin import LinkedInClient
from app.core.config import settings
from app.core.security import verify_api_token


_linkedin_client_instance: Optional[LinkedInClient] = None


def get_linkedin_client() -> LinkedInClient:
    """Provide a shared LinkedInClient instance."""
    global _linkedin_client_instance
    if _linkedin_client_instance is None:
        _linkedin_client_instance = LinkedInClient()
    return _linkedin_client_instance


async def cleanup_client() -> None:
    """Close the global client instance on shutdown."""
    global _linkedin_client_instance
    if _linkedin_client_instance is not None:
        await _linkedin_client_instance.aclose()
        _linkedin_client_instance = None
