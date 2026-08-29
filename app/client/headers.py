"""Browser header generation and CSRF token extraction."""

import secrets
from typing import Dict, Optional


def extract_csrf_token(jsessionid: Optional[str]) -> str:
    """
    Extract or format the CSRF token from a JSESSIONID cookie.
    
    If JSESSIONID is enclosed in quotes, strip them for the header value,
    or ensure the 'ajax:' prefix is formatted cleanly.
    """
    if not jsessionid:
        # Generate a random 19-digit token if none provided
        random_token = "".join([str(secrets.randbelow(10)) for _ in range(19)])
        return f"ajax:{random_token}"

    token = jsessionid.strip().strip('"').strip("'")
    if not token.startswith("ajax:"):
        token = f"ajax:{token}"
    return token


def build_voyager_headers(
    li_at: Optional[str] = None,
    jsessionid: Optional[str] = None,
) -> Dict[str, str]:
    """
    Generate authentic browser headers mimicking official LinkedIn desktop web traffic.
    """
    csrf_token = extract_csrf_token(jsessionid)

    # Format Cookie header
    cookie_parts = []
    if li_at:
        cookie_parts.append(f"li_at={li_at.strip()}")
    
    # Format JSESSIONID cookie with quotes as LinkedIn expects
    clean_jsessionid = csrf_token
    cookie_parts.append(f'JSESSIONID="{clean_jsessionid}"')
    
    # Common helper cookies
    cookie_parts.append("lang=v=2&lang=en-us")
    cookie_parts.append("bcookie=\"v=2&" + secrets.token_hex(16) + "\"")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "application/vnd.linkedin.normalized+json+2.1",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "X-RestLi-Protocol-Version": "2.0.0",
        "X-Li-Lang": "en_US",
        "X-Li-Page-Instance": "urn:li:page:d_flagship3_profile_view_base;b+rVn9v3T/S800FmJg==",
        "X-Li-Track": '{"clientVersion":"1.1.26732","osName":"web","timezoneOffset":0,"deviceFormFactor":"DESKTOP"}',
        "Csrf-Token": csrf_token,
        "Cookie": "; ".join(cookie_parts),
        "Sec-Ch-Ua": '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"macOS"',
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "Referer": "https://www.linkedin.com/feed/",
    }

    return headers

