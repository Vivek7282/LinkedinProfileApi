"""FastAPI route endpoints for LinkedIn Profile extraction."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from app.api.deps import get_linkedin_client
from app.client.linkedin import LinkedInClient
from app.core.config import settings
from app.core.security import verify_api_token
from app.schemas.request import ProfileRequest
from app.schemas.response import (
    ErrorResponse,
    HealthResponse,
    ProfileResponse,
)

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="API Health & Session Status",
    description="Check the operational status of the service and whether default backend LinkedIn credentials are configured.",
    tags=["System"],
)
async def health_check(
    client: LinkedInClient = Depends(get_linkedin_client),
) -> HealthResponse:
    """Return service status and authentication readiness."""
    is_auth_configured = settings.has_linkedin_credentials
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        authenticated=is_auth_configured,
    )


@router.get(
    "/profile",
    response_model=ProfileResponse,
    summary="Get LinkedIn Profile Data (GET)",
    description=(
        "Retrieve structured LinkedIn profile information by passing a profile URL or vanity username. "
        "Optionally supply your own session cookies via `X-LinkedIn-Li-At` and `X-LinkedIn-JSessionId` headers."
    ),
    dependencies=[Depends(verify_api_token)],
    responses={
        200: {"model": ProfileResponse, "description": "Profile successfully retrieved and parsed."},
        400: {"model": ErrorResponse, "description": "Invalid URL or vanity identifier."},
        401: {"model": ErrorResponse, "description": "Missing or invalid LinkedIn authentication credentials."},
        403: {"model": ErrorResponse, "description": "LinkedIn challenge / bot detection triggered."},
        404: {"model": ErrorResponse, "description": "LinkedIn profile not found or private."},
        429: {"model": ErrorResponse, "description": "LinkedIn rate limit encountered."},
        500: {"model": ErrorResponse, "description": "Internal server or upstream error."},
    },
    tags=["Profile"],
)
async def get_profile_by_query(
    url: str = Query(
        ...,
        description="Full LinkedIn profile URL (e.g. 'https://www.linkedin.com/in/williamhgates') or vanity slug ('williamhgates')",
        examples=["https://www.linkedin.com/in/williamhgates", "williamhgates"],
    ),
    client: LinkedInClient = Depends(get_linkedin_client),
) -> ProfileResponse:
    """Fetch LinkedIn profile via GET query string."""
    req = ProfileRequest(url=url)
    profile_data = await client.get_profile(req.url)
    return ProfileResponse(
        success=True,
        status_code=status.HTTP_200_OK,
        message=f"Successfully extracted profile for '{profile_data.vanity_name}'.",
        data=profile_data,
    )


@router.post(
    "/profile",
    response_model=ProfileResponse,
    summary="Get LinkedIn Profile Data (POST)",
    description=(
        "Retrieve structured LinkedIn profile information by passing a JSON body. "
        "Supports optional per-request LinkedIn session credentials ('li_at' and 'jsessionid') inside the payload."
    ),
    dependencies=[Depends(verify_api_token)],
    responses={
        200: {"model": ProfileResponse, "description": "Profile successfully retrieved and parsed."},
        400: {"model": ErrorResponse, "description": "Invalid URL or vanity identifier."},
        401: {"model": ErrorResponse, "description": "Missing or invalid LinkedIn authentication credentials."},
        403: {"model": ErrorResponse, "description": "LinkedIn challenge / bot detection triggered."},
        404: {"model": ErrorResponse, "description": "LinkedIn profile not found or private."},
        429: {"model": ErrorResponse, "description": "LinkedIn rate limit encountered."},
        500: {"model": ErrorResponse, "description": "Internal server or upstream error."},
    },
    tags=["Profile"],
)
async def get_profile_by_body(
    request: ProfileRequest,
    client: LinkedInClient = Depends(get_linkedin_client),
) -> ProfileResponse:
    """Fetch LinkedIn profile via POST JSON payload."""
    active_client = client
    if request.li_at and request.li_at.strip():
        active_client = LinkedInClient(
            li_at=request.li_at.strip(),
            jsessionid=request.jsessionid.strip() if request.jsessionid else None,
        )

    profile_data = await active_client.get_profile(request.url)
    return ProfileResponse(
        success=True,
        status_code=status.HTTP_200_OK,
        message=f"Successfully extracted profile for '{profile_data.vanity_name}'.",
        data=profile_data,
    )
