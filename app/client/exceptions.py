"""Custom exceptions for the LinkedIn Client."""


class LinkedInClientError(Exception):
    """Base exception for all LinkedIn Client errors."""

    def __init__(self, message: str, status_code: int = 500, error_code: str = "LINKEDIN_ERROR"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code


class LinkedInAuthError(LinkedInClientError):
    """Raised when authentication fails or session cookies (li_at / JSESSIONID) are invalid or expired."""

    def __init__(
        self,
        message: str = "LinkedIn authentication failed. Your session cookies (li_at / JSESSIONID) may be expired or missing.",
    ):
        super().__init__(message=message, status_code=401, error_code="AUTHENTICATION_FAILED")


class ProfileNotFoundError(LinkedInClientError):
    """Raised when the requested LinkedIn profile does not exist or is private."""

    def __init__(self, identifier: str):
        super().__init__(
            message=f"LinkedIn profile '{identifier}' was not found. Please verify the URL or username.",
            status_code=404,
            error_code="PROFILE_NOT_FOUND",
        )
        self.identifier = identifier


class LinkedInRateLimitError(LinkedInClientError):
    """Raised when LinkedIn responds with 429 Too Many Requests."""

    def __init__(
        self,
        message: str = "LinkedIn rate limit encountered. Please wait before making further requests.",
    ):
        super().__init__(message=message, status_code=429, error_code="RATE_LIMIT_EXCEEDED")


class LinkedInChallengeError(LinkedInClientError):
    """Raised when LinkedIn triggers an anti-bot checkpoint or CAPTCHA."""

    def __init__(
        self,
        message: str = "LinkedIn anti-bot checkpoint triggered. The account requires browser verification or proxy rotation.",
    ):
        super().__init__(message=message, status_code=403, error_code="CHALLENGE_REQUIRED")


class LinkedInServerError(LinkedInClientError):
    """Raised when LinkedIn returns an unexpected 5xx server error."""

    def __init__(
        self,
        message: str = "LinkedIn server returned an error while retrieving profile details.",
        status_code: int = 502,
    ):
        super().__init__(message=message, status_code=status_code, error_code="LINKEDIN_UPSTREAM_ERROR")


class InvalidURLError(LinkedInClientError):
    """Raised when an invalid LinkedIn profile URL format is supplied."""

    def __init__(self, url: str):
        super().__init__(
            message=f"Unable to extract a valid LinkedIn vanity username from URL: '{url}'",
            status_code=400,
            error_code="INVALID_URL",
        )

