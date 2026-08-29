"""FastAPI dependencies."""

from typing import Optional
from fastapi import Header
from app.client.linkedin import LinkedInClient
from app.core.config import settings
from app.core.security import verify_api_token

_linkedin_client_instance: Optional[LinkedInClient] = None


def get_linkedin_client(
    x_linkedin_li_at: Optional[str] = Header(
        default=None,
        alias="X-LinkedIn-Li-At",
        description="Optional: Bring Your Own LinkedIn li_at cookie for this request.",
    ),
    x_linkedin_jsessionid: Optional[str] = Header(
        default=None,
        alias="X-LinkedIn-JSessionId",
        description="Optional: Bring Your Own LinkedIn JSESSIONID cookie for this request.",
    ),
) -> LinkedInClient:
    """
    Provide a LinkedInClient instance.
    If the client provides custom cookies via request headers, instantiate a client for them.
    Otherwise, reuse the server's shared backend client.
    """
    if x_linkedin_li_at and x_linkedin_li_at.strip():
        return LinkedInClient(
            li_at=x_linkedin_li_at.strip(),
            jsessionid=x_linkedin_jsessionid.strip() if x_linkedin_jsessionid else None,
        )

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
