# API Reference Documentation

Comprehensive guide to all endpoints, request parameters, response schemas, and status codes for the **LinkedIn Profile API**.

---

## Base URL & Interactive Docs

- **Base URL**: `http://localhost:8000/api/v1` (or your public HTTPS domain)
- **Swagger UI (Interactive)**: `/docs`
- **ReDoc UI**: `/redoc`
- **OpenAPI JSON Spec**: `/api/v1/openapi.json`

---

## Authentication

### 1. Backend LinkedIn Authentication
The server authenticates to LinkedIn's internal endpoints using the configured `LINKEDIN_LI_AT` and `LINKEDIN_JSESSIONID` session cookies.

### 2. Client API Key / Bearer Token (Optional)
If `API_BEARER_TOKEN` is configured on the server, clients must supply the token in requests using either:
- `Authorization: Bearer <YOUR_API_TOKEN>`
- `X-API-Key: <YOUR_API_TOKEN>`

---

## Endpoints

### 1. Health & Session Check

Check API liveness and whether LinkedIn session credentials are configured.

- **Method**: `GET`
- **Path**: `/api/v1/health`
- **Auth**: None

#### Example Request
```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

#### Example Response (200 OK)
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "authenticated": true,
  "timestamp": "2026-08-29T07:30:00.000000+00:00"
}
```

---

### 2. Fetch Profile via Query Parameter (GET)

Retrieve complete profile data by passing the profile URL or vanity username in the query string.

- **Method**: `GET`
- **Path**: `/api/v1/profile`
- **Query Parameters**:
  - `url` (string, required): Full LinkedIn profile URL or public vanity username slug.

#### Example Request
```bash
curl -X GET "http://localhost:8000/api/v1/profile?url=https://www.linkedin.com/in/williamhgates" \
  -H "Authorization: Bearer your_api_token_if_configured"
```

---

### 3. Fetch Profile via JSON Body (POST)

Retrieve complete profile data by sending a JSON request payload.

- **Method**: `POST`
- **Path**: `/api/v1/profile`
- **Headers**: `Content-Type: application/json`
- **Request Body**:
```json
{
  "url": "https://www.linkedin.com/in/williamhgates"
}
```

#### Example Request
```bash
curl -X POST "http://localhost:8000/api/v1/profile" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_api_token_if_configured" \
  -d '{
    "url": "https://www.linkedin.com/in/williamhgates"
  }'
```

---

## Response Schema

### Full Profile Response (200 OK)

```json
{
  "success": true,
  "status_code": 200,
  "message": "Successfully extracted profile for 'williamhgates'.",
  "timestamp": "2026-08-29T07:30:00.000000+00:00",
  "data": {
    "vanity_name": "williamhgates",
    "profile_url": "https://www.linkedin.com/in/williamhgates",
    "entity_urn": "urn:li:fs_profile:ACoAAA8BYqEBCGLgT1GjYqg",
    "first_name": "Bill",
    "last_name": "Gates",
    "full_name": "Bill Gates",
    "headline": "Co-chair, Bill & Melinda Gates Foundation",
    "about": "Co-chair of the Bill & Melinda Gates Foundation. Founder of Breakthrough Energy. Co-founder of Microsoft.",
    "industry_name": "Philanthropy",
    "location": {
      "location_name": "Seattle, Washington, United States",
      "geo_country_name": "United States",
      "geo_country_urn": "urn:li:fs_geo:103644278",
      "postal_code": "98101"
    },
    "birth_date": "Oct 28 1955",
    "profile_picture": {
      "original_url": "https://media.licdn.com/dms/image/D5603AQFv/large.jpg",
      "artifacts": [
        {
          "width": 100,
          "height": 100,
          "url": "https://media.licdn.com/dms/image/D5603AQFv/small.jpg"
        },
        {
          "width": 400,
          "height": 400,
          "url": "https://media.licdn.com/dms/image/D5603AQFv/large.jpg"
        }
      ]
    },
    "background_cover_picture": {
      "original_url": "https://media.licdn.com/dms/image/D5616AQ/banner.jpg",
      "artifacts": [
        {
          "width": 800,
          "height": 200,
          "url": "https://media.licdn.com/dms/image/D5616AQ/banner.jpg"
        }
      ]
    },
    "experience": [
      {
        "company_name": "Bill & Melinda Gates Foundation",
        "company_urn": "urn:li:fs_miniCompany:12345",
        "company_logo_url": "https://media.licdn.com/dms/image/gates_logo/logo.png",
        "title": "Co-chair",
        "location_name": "Seattle, WA",
        "employment_type": "Full-time",
        "date_range": {
          "start_month": 1,
          "start_year": 2000,
          "end_month": null,
          "end_year": null,
          "start_date_formatted": "Jan 2000",
          "end_date_formatted": "Present"
        },
        "is_current": true,
        "description": "Guided by the belief that every life has equal value, the Bill & Melinda Gates Foundation works to help all people lead healthy, productive lives."
      }
    ],
    "education": [
      {
        "school_name": "Harvard University",
        "school_urn": "urn:li:fs_miniSchool:18483",
        "school_logo_url": "https://media.licdn.com/dms/image/harvard/harvard.png",
        "degree_name": "Honorary Doctorate",
        "field_of_study": "Law",
        "grade": null,
        "date_range": {
          "start_month": null,
          "start_year": 1973,
          "end_month": null,
          "end_year": 1975,
          "start_date_formatted": "1973",
          "end_date_formatted": "1975"
        },
        "activities": "Currier House, Harvard Computing Lab",
        "description": "Left early to found Microsoft."
      }
    ],
    "skills": [
      {
        "name": "Philanthropy",
        "endorsements_count": 999
      },
      {
        "name": "Software Development",
        "endorsements_count": 500
      }
    ],
    "certifications": [
      {
        "name": "Honorary Knight Commander of the Order of the British Empire (KBE)",
        "authority": "British Crown",
        "license_number": "KBE-2005",
        "url": "https://www.royal.uk",
        "issue_date": "Mar 2005",
        "expiration_date": null,
        "display_source": "royal.uk"
      }
    ],
    "languages": [
      {
        "name": "English",
        "proficiency": "Native or bilingual proficiency"
      }
    ],
    "volunteer_experience": [
      {
        "role": "Global Health Champion",
        "organization_name": "Global Polio Eradication Initiative",
        "cause": "Health",
        "date_range": {
          "start_month": null,
          "start_year": 2008,
          "end_month": null,
          "end_year": null,
          "start_date_formatted": "2008",
          "end_date_formatted": "Present"
        },
        "description": "Supporting global eradication of polio."
      }
    ],
    "honors_awards": [
      {
        "title": "Presidential Medal of Freedom",
        "issuer": "Executive Office of the President of the United States",
        "issue_date": "Nov 2016",
        "description": "Awarded by President Barack Obama for contributions to philanthropy."
      }
    ],
    "projects": [
      {
        "title": "Breakthrough Energy",
        "occupation": "Founder",
        "date_range": {
          "start_month": null,
          "start_year": 2015,
          "end_month": null,
          "end_year": null,
          "start_date_formatted": "2015",
          "end_date_formatted": "Present"
        },
        "url": "https://www.breakthroughenergy.org",
        "description": "Accelerating the innovation needed to reach net-zero emissions."
      }
    ],
    "publications": [
      {
        "name": "How to Avoid a Climate Disaster",
        "publisher": "Knopf",
        "publication_date": "Feb 2021",
        "url": "https://www.gatesnotes.com",
        "description": "The solutions we have and the breakthroughs we need."
      }
    ]
  }
}
```

---

## Error Codes & Status Codes

| HTTP Status | Error Code | Description |
| :--- | :--- | :--- |
| **400** | `INVALID_URL` | The provided string could not be parsed into a valid LinkedIn vanity username. |
| **401** | `AUTHENTICATION_FAILED` | LinkedIn session cookies (`li_at` / `JSESSIONID`) are missing or expired. |
| **403** | `CHALLENGE_REQUIRED` | LinkedIn anti-bot security checkpoint or CAPTCHA triggered. |
| **404** | `PROFILE_NOT_FOUND` | Profile does not exist, was renamed, or is private/hidden. |
| **422** | `VALIDATION_ERROR` | Required query parameters or JSON body fields are missing. |
| **429** | `RATE_LIMIT_EXCEEDED` | LinkedIn temporary rate limit exceeded. Backoff and retry later. |
| **500** | `INTERNAL_SERVER_ERROR` | Internal server exception. |
| **502** | `LINKEDIN_UPSTREAM_ERROR` | LinkedIn servers returned an upstream error or unexpected status code. |

#### Error Response Envelope Example
```json
{
  "success": false,
  "status_code": 404,
  "error_code": "PROFILE_NOT_FOUND",
  "message": "LinkedIn profile 'unknown-user' was not found. Please verify the URL or username.",
  "timestamp": "2026-08-29T07:30:00.000000+00:00"
}
```

