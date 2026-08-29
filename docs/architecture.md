# Architecture & Reverse Engineering Methodology

This document outlines the internal architecture, network mechanics, and reverse-engineering approach used to extract structured profile information directly from LinkedIn's internal endpoints without browser automation.

---

## 1. High-Level Architecture

```
                                  ┌────────────────────────┐
                                  │      Client / App      │
                                  └───────────┬────────────┘
                                              │ HTTP Request
                                              ▼
                                  ┌────────────────────────┐
                                  │    FastAPI Application  │
                                  │  (Input validation,    │
                                  │   auth, rate limiting) │
                                  └───────────┬────────────┘
                                              │
                                              ▼
                                  ┌────────────────────────┐
                                  │     LinkedInClient     │
                                  │  (httpx Async Client)  │
                                  └───────────┬────────────┘
                                              │ Emulated Voyager Protocol
                                              │ + CSRF & Cookie Headers
                                              ▼
                                  ┌────────────────────────┐
                                  │  LinkedIn Voyager API  │
                                  │  (/voyager/api/...)    │
                                  └───────────┬────────────┘
                                              │ Raw Voyager JSON / Dash JSON
                                              ▼
                                  ┌────────────────────────┐
                                  │      Parser Engine     │
                                  │ (profile_parser.py)    │
                                  └───────────┬────────────┘
                                              │ Strongly-Typed Pydantic Data
                                              ▼
                                  ┌────────────────────────┐
                                  │    ProfileResponse     │
                                  └────────────────────────┘
```

---

## 2. Reverse Engineering LinkedIn's Internal APIs

LinkedIn's desktop and mobile single-page application (SPA) communicates with backend microservices through an internal REST API framework called **Rest.li** and the **Voyager / Dash API**.

### Key Endpoints Used

1. **Profile View Primary Endpoint**:
   ```http
   GET https://www.linkedin.com/voyager/api/identity/profiles/{vanity_name}/profileView
   ```
   - **Purpose**: Returns the composite profile card containing personal bio, positions, educations, skills, certifications, honors, projects, and media vectors.

2. **Dash Profiles Fallback Endpoint**:
   ```http
   GET https://www.linkedin.com/voyager/api/identity/dash/profiles?q=memberIdentity&memberIdentity={vanity_name}&decorationId=com.linkedin.voyager.dash.deco.identity.profile.FullProfileWithEntities-1
   ```
   - **Purpose**: Modern GraphQL/Dash representation returning normalized heterogeneous entities under an `included` array.

3. **Session Verification Endpoint**:
   ```http
   GET https://www.linkedin.com/voyager/api/me
   ```
   - **Purpose**: Verifies whether the supplied session cookies are authenticated and active.

---

## 3. Protocol & Header Emulation

LinkedIn enforces strict security checks on requests hitting Voyager endpoints:
- **Rest.li Protocol Version**: `X-RestLi-Protocol-Version: 2.0.0`
- **CSRF Protection**: The `Csrf-Token` request header must match the value of the `JSESSIONID` cookie (typically formatted as `ajax:<token>`).
- **Language Tracking**: `X-Li-Lang: en_US`
- **Client Version & Page Instance Tracking**: `X-Li-Track` and `X-Li-Page-Instance` headers.
- **Client Hints**: Standard modern Chromium `Sec-Ch-Ua`, `Sec-Ch-Ua-Mobile`, `Sec-Ch-Ua-Platform`, `Sec-Fetch-Dest`, `Sec-Fetch-Mode`, and `Sec-Fetch-Site`.

---

## 4. Image Vector Resolution

LinkedIn stores user profile and banner photos as **VectorImage** objects instead of plain static URLs. A VectorImage contains:
- `rootUrl`: Base CDN path (e.g. `https://media.licdn.com/dms/image/...`)
- `artifacts`: An array of resolution objects, each containing:
  - `width`
  - `height`
  - `fileIdentifyingUrlPathSegment`

The parser calculates the maximum pixel area (`width * height`) to dynamically construct the highest available resolution image URL for both avatars and banner headers.

---

## 5. Security & Anti-Detection Best Practices

1. **Pure HTTP / No Browser Footprint**: Direct HTTP requests eliminate resource-heavy browser rendering, canvas fingerprinting, and webdriver detection.
2. **Exponential Backoff**: Automatic retry with exponential delay when encountering network jitters or HTTP 429 status codes.
3. **Proxy Support**: Native HTTP / SOCKS5 proxy support allows seamless integration with residential proxy networks for high-volume enterprise throughput.
4. **Secret Isolation**: All credentials remain strictly within `.env` and environment variables, completely separated from application logic and version control.

