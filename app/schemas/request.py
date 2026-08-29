"""Request validation models."""

import re
from typing import Optional
from urllib.parse import urlparse
from pydantic import BaseModel, Field, field_validator


class ProfileRequest(BaseModel):
    """Input payload accepting a LinkedIn profile URL or public vanity username."""

    url: str = Field(
        ...,
        description="LinkedIn profile URL (e.g. 'https://www.linkedin.com/in/williamhgates') or vanity slug ('williamhgates')",
        examples=["https://www.linkedin.com/in/williamhgates", "williamhgates"],
    )
    li_at: Optional[str] = Field(
        default=None,
        description="Optional client-supplied LinkedIn li_at cookie (overrides server backend credentials).",
    )
    jsessionid: Optional[str] = Field(
        default=None,
        description="Optional client-supplied LinkedIn JSESSIONID cookie (overrides server backend credentials).",
    )

    @field_validator("url")
    @classmethod
    def validate_and_clean_url(cls, v: str) -> str:
        """Ensure the URL is a non-empty string and extract clean format."""
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("LinkedIn profile URL or vanity identifier cannot be empty.")
        return cleaned

    @property
    def public_id(self) -> str:
        """Extract the public vanity identifier from the URL or return the slug directly."""
        return extract_vanity_name(self.url)


def extract_vanity_name(url_or_slug: str) -> str:
    """
    Extract the clean LinkedIn vanity name / public ID from a URL or raw slug.
    
    Supported input formats:
    - https://www.linkedin.com/in/satyanadella/
    - https://linkedin.com/in/satyanadella?miniProfileUrn=...
    - http://www.linkedin.com/in/satyanadella
    - in/satyanadella
    - /in/satyanadella/
    - satyanadella
    """
    raw = url_or_slug.strip()

    # Remove trailing slash
    raw = raw.rstrip("/")

    # If it's a full URL or has protocol/domain
    if "linkedin.com" in raw.lower() or raw.startswith("http://") or raw.startswith("https://"):
        parsed = urlparse(raw if "://" in raw else f"https://{raw}")
        path = parsed.path.strip("/")
        parts = path.split("/")
        if "in" in parts:
            idx = parts.index("in")
            if idx + 1 < len(parts):
                slug = parts[idx + 1]
                # Strip any query parameters or fragments that might remain
                slug = slug.split("?")[0].split("#")[0]
                if slug:
                    return slug
        elif parts:
            # Fallback to the last non-empty path element
            slug = parts[-1].split("?")[0].split("#")[0]
            if slug:
                return slug

    # If starts with in/ or /in/
    if raw.startswith("/in/"):
        raw = raw[4:]
    elif raw.startswith("in/"):
        raw = raw[3:]

    # Remove any query params or hash fragments
    slug = raw.split("?")[0].split("#")[0].strip("/")

    # Sanity check: vanity IDs should not be empty
    if not slug:
        raise ValueError(f"Could not extract a valid LinkedIn profile username from '{url_or_slug}'")

    return slug
