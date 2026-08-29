"""Pure reverse-engineered asynchronous LinkedIn HTTP Client."""

import asyncio
import logging
from typing import Any, Dict, Optional
import httpx
from app.client.exceptions import (
    InvalidURLError,
    LinkedInAuthError,
    LinkedInChallengeError,
    LinkedInRateLimitError,
    LinkedInServerError,
    ProfileNotFoundError,
)
from app.client.headers import build_voyager_headers
from app.core.config import settings
from app.parser.profile_parser import parse_linkedin_profile_response
from app.schemas.profile import ProfileData
from app.schemas.request import extract_vanity_name

logger = logging.getLogger("linkedin_api.client")


class LinkedInClient:
    """
    Reverse-engineered LinkedIn Voyager & Dash API client.
    Hits internal LinkedIn endpoints directly via HTTP without browser overhead.
    """

    VOYAGER_BASE_URL = "https://www.linkedin.com/voyager/api"

    def __init__(
        self,
        li_at: Optional[str] = None,
        jsessionid: Optional[str] = None,
        proxy_url: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        self.li_at = (li_at if li_at is not None else (settings.LINKEDIN_LI_AT or "")).strip()
        self.jsessionid = (jsessionid if jsessionid is not None else (settings.LINKEDIN_JSESSIONID or "")).strip()
        self.proxy_url = proxy_url or settings.PROXY_URL
        self.timeout = timeout or settings.REQUEST_TIMEOUT_SECONDS

        self._headers = build_voyager_headers(
            li_at=self.li_at,
            jsessionid=self.jsessionid,
        )
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or initialize the underlying httpx AsyncClient."""
        if self._client is None or self._client.is_closed:
            transport = None
            if self.proxy_url:
                transport = httpx.AsyncHTTPTransport(proxy=self.proxy_url)

            self._client = httpx.AsyncClient(
                headers=self._headers,
                timeout=httpx.Timeout(self.timeout, connect=10.0),
                transport=transport,
                follow_redirects=False,
                http2=False,
            )
        return self._client

    async def aclose(self) -> None:
        """Close the underlying HTTP client session."""
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()

    async def check_session_health(self) -> bool:
        """
        Verify if the configured LinkedIn credentials/cookies are active and valid.
        Hits LinkedIn's internal /me endpoint.
        """
        if not self.li_at:
            return False

        url = f"{self.VOYAGER_BASE_URL}/me"
        try:
            client = await self._get_client()
            response = await client.get(url)
            if response.status_code == 200:
                return True
            logger.warning(
                f"Session health check returned status {response.status_code}: {response.text[:150]}"
            )
            return False
        except Exception as e:
            logger.error(f"Error checking session health: {str(e)}")
            return False

    async def get_profile(self, url_or_slug: str) -> ProfileData:
        """
        Fetch and parse a complete LinkedIn profile by its public profile URL or vanity username.
        """
        # Validate and extract vanity identifier
        try:
            vanity_name = extract_vanity_name(url_or_slug)
        except Exception as e:
            raise InvalidURLError(url_or_slug) from e

        logger.info(f"Fetching LinkedIn profile for vanity identifier: '{vanity_name}'")

        if not self.li_at:
            logger.error("Attempted to fetch profile without LINKEDIN_LI_AT cookie configured.")
            raise LinkedInAuthError(
                "LINKEDIN_LI_AT cookie is missing. Please configure your LinkedIn session credentials in .env."
            )

        client = await self._get_client()

        # Primary Dash profiles endpoint
        dash_url = f"{self.VOYAGER_BASE_URL}/identity/dash/profiles"
        params = {
            "q": "memberIdentity",
            "memberIdentity": vanity_name,
            "decorationId": "com.linkedin.voyager.dash.deco.identity.profile.FullProfileWithEntities-1",
        }

        last_exception = None
        for attempt in range(1, settings.MAX_RETRIES + 1):
            try:
                response = await client.get(dash_url, params=params)
                logger.debug(
                    f"LinkedIn Dash profiles response [{response.status_code}] for '{vanity_name}' (attempt {attempt})"
                )

                if response.status_code == 200:
                    raw_data = response.json()
                    # Check if profile is empty / not found
                    included = raw_data.get("included", [])
                    data_obj = raw_data.get("data", {})
                    if not included and not data_obj.get("entityUrn"):
                        raise ProfileNotFoundError(vanity_name)

                    return parse_linkedin_profile_response(
                        raw_json=raw_data,
                        fallback_vanity_name=vanity_name,
                    )

                # HTTP 302: Session invalidation redirect by LinkedIn
                if response.status_code == 302:
                    set_cookie = response.headers.get("set-cookie", "")
                    if "delete me" in set_cookie or "li_at" in set_cookie:
                        raise LinkedInAuthError(
                            "LinkedIn rejected session cookies (li_at / JSESSIONID). "
                            "Your session is expired or logged out. Please obtain fresh cookies from your browser and update .env."
                        )
                    raise LinkedInAuthError(
                        "LinkedIn redirected the request. Your session credentials may be invalid."
                    )

                if response.status_code == 404:
                    # Fallback to query without decorationId
                    fallback_profile = await self._try_simple_dash_fallback(client, vanity_name)
                    if fallback_profile:
                        return fallback_profile
                    raise ProfileNotFoundError(vanity_name)

                if response.status_code in (401, 403):
                    text_lower = response.text.lower()
                    if "checkpoint" in text_lower or "challenge" in text_lower or "captcha" in text_lower:
                        raise LinkedInChallengeError()
                    if "csrf" in text_lower:
                        raise LinkedInAuthError(
                            "LinkedIn CSRF validation failed. Ensure LINKEDIN_JSESSIONID in .env matches the JSESSIONID cookie exactly (e.g. ajax:1234567890)."
                        )
                    raise LinkedInAuthError()

                if response.status_code == 410:
                    # Endpoint retired or member gone
                    raise ProfileNotFoundError(vanity_name)

                if response.status_code == 429:
                    if attempt < settings.MAX_RETRIES:
                        sleep_time = settings.RETRY_DELAY_SECONDS * (2 ** (attempt - 1))
                        logger.warning(
                            f"Rate limited (429). Retrying in {sleep_time}s (attempt {attempt}/{settings.MAX_RETRIES})..."
                        )
                        await asyncio.sleep(sleep_time)
                        continue
                    raise LinkedInRateLimitError()

                if response.status_code >= 500:
                    if attempt < settings.MAX_RETRIES:
                        sleep_time = settings.RETRY_DELAY_SECONDS * attempt
                        await asyncio.sleep(sleep_time)
                        continue
                    raise LinkedInServerError(
                        f"LinkedIn upstream returned error status {response.status_code}",
                        status_code=response.status_code,
                    )

                raise LinkedInServerError(
                    f"Unexpected response status {response.status_code} from LinkedIn API.",
                    status_code=response.status_code,
                )

            except (ProfileNotFoundError, LinkedInAuthError, LinkedInChallengeError, LinkedInRateLimitError):
                raise
            except httpx.RequestError as e:
                logger.warning(f"HTTP request error during attempt {attempt}: {str(e)}")
                last_exception = e
                if attempt < settings.MAX_RETRIES:
                    await asyncio.sleep(settings.RETRY_DELAY_SECONDS * attempt)
                    continue

        raise LinkedInServerError(
            f"Failed to fetch profile after {settings.MAX_RETRIES} attempts. Details: {str(last_exception)}"
        )

    async def _try_simple_dash_fallback(
        self, client: httpx.AsyncClient, vanity_name: str
    ) -> Optional[ProfileData]:
        """
        Fallback query without decorationId if full decoration failed.
        """
        dash_url = f"{self.VOYAGER_BASE_URL}/identity/dash/profiles"
        params = {
            "q": "memberIdentity",
            "memberIdentity": vanity_name,
        }
        try:
            response = await client.get(dash_url, params=params)
            if response.status_code == 200:
                raw_json = response.json()
                return parse_linkedin_profile_response(
                    raw_json=raw_json, fallback_vanity_name=vanity_name
                )
        except Exception as e:
            logger.debug(f"Dash fallback failed for {vanity_name}: {str(e)}")
        return None
