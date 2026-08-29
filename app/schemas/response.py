"""Standardized API response wrappers."""

from datetime import datetime, timezone
from typing import Generic, Optional, TypeVar
from pydantic import BaseModel, Field
from app.schemas.profile import ProfileData

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard API envelope for responses."""

    success: bool = Field(default=True, description="Indicates if the request succeeded")
    status_code: int = Field(default=200, description="HTTP status code")
    message: str = Field(default="Operation completed successfully.", description="Status message")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC timestamp",
    )
    data: Optional[T] = Field(default=None, description="Response payload")


class ProfileResponse(APIResponse[ProfileData]):
    """Specific envelope for single profile query response."""

    data: Optional[ProfileData] = Field(
        default=None, description="The parsed structured LinkedIn profile data"
    )


class HealthResponse(BaseModel):
    """Health check payload."""

    status: str = Field(default="healthy", description="Application health status")
    version: str = Field(default="1.0.0", description="API version")
    authenticated: bool = Field(
        default=False,
        description="Whether LinkedIn credentials/cookies are configured",
    )
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 UTC timestamp",
    )


class ErrorResponse(BaseModel):
    """Standard error response format."""

    success: bool = Field(default=False)
    status_code: int = Field(...)
    error_code: str = Field(..., description="Machine-readable error identifier")
    message: str = Field(..., description="Human-readable error details")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

