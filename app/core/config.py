"""Application configuration loaded from environment variables."""

from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for LinkedIn Profile API."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    APP_NAME: str = "LinkedIn Profile Scraper API"
    APP_ENV: str = "production"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    API_PREFIX: str = "/api/v1"

    # Security & API Protection
    API_BEARER_TOKEN: Optional[str] = None
    CORS_ORIGINS: str = "*"

    # LinkedIn Credentials (Session cookies)
    LINKEDIN_LI_AT: Optional[str] = Field(
        default=None,
        description="The li_at authentication session cookie from LinkedIn.",
    )
    LINKEDIN_JSESSIONID: Optional[str] = Field(
        default=None,
        description="The JSESSIONID cookie (CSRF token) from LinkedIn.",
    )

    # Networking & Timeouts
    REQUEST_TIMEOUT_SECONDS: float = 15.0
    MAX_RETRIES: int = 3
    RETRY_DELAY_SECONDS: float = 1.0
    PROXY_URL: Optional[str] = Field(
        default=None,
        description="Optional HTTP/HTTPS/SOCKS proxy URL.",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Convert comma-separated CORS_ORIGINS string to list."""
        if not self.CORS_ORIGINS or self.CORS_ORIGINS.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def has_linkedin_credentials(self) -> bool:
        """Check if required LinkedIn cookies are configured."""
        return bool(self.LINKEDIN_LI_AT and self.LINKEDIN_LI_AT.strip())


settings = Settings()

