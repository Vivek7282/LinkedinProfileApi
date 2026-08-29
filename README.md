<div align="center">

# 🚀 LinkedIn Profile Scraper API (FastAPI)

**A high-performance, reverse-engineered REST API that extracts full structured profile data from LinkedIn without using a browser.**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?style=flat&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-blue.svg?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-22%2F22%20Passing-brightgreen.svg)]()
[![Deployment](https://img.shields.io/badge/Render-Live%20HTTPS-success.svg?logo=render&logoColor=white)](https://linkedinprofileapi-jaug.onrender.com/docs)

</div>

---

## 🌐 Live Public Deployment

The API is deployed and publicly accessible over HTTPS on Render:

| Resource | URL |
| :--- | :--- |
| **Live Base URL** | `https://linkedinprofileapi-jaug.onrender.com` |
| **Interactive Swagger UI** | [https://linkedinprofileapi-jaug.onrender.com/docs](https://linkedinprofileapi-jaug.onrender.com/docs) |
| **ReDoc Documentation** | [https://linkedinprofileapi-jaug.onrender.com/redoc](https://linkedinprofileapi-jaug.onrender.com/redoc) |
| **System Health Check** | [https://linkedinprofileapi-jaug.onrender.com/api/v1/health](https://linkedinprofileapi-jaug.onrender.com/api/v1/health) |

---

## 📖 Overview

This API directly interacts with LinkedIn's internal **Voyager & Dash REST API** endpoints to fetch complete, rich profile data from any public LinkedIn profile URL or vanity username.

### ✨ Key Features
- ⚡ **Pure Reverse-Engineered HTTP**: Directly queries LinkedIn's internal Dash & Voyager endpoints via asynchronous `httpx`. **Zero browser overhead** (no Puppeteer, Playwright, or Selenium).
- 🧩 **Comprehensive Profile Extraction**: Extracts **Name, Headline, About Bio, Location, Work Experiences, Education History, Skills with Endorsement Counts, Certifications, Languages, Volunteer Experiences, Honors & Awards, Projects, Publications, and High-Resolution Profile/Banner Pictures**.
- 🛡️ **Zero Secret Leaks**: Configured strictly via environment variables (`.env`), keeping credentials completely out of source control.
- 👥 **Dual-Mode Authentication**:
  - **Hosted Backend Mode (Default)**: Callers can query the public API without providing any credentials — the server uses its configured backend session.
  - **Bring Your Own Credentials (BYOC)**: Callers can optionally supply their own `li_at` and `JSESSIONID` cookies via HTTP headers or JSON payload.
- 🔄 **Smart URL Normalization**: Automatically extracts vanity handles from full URLs (`https://www.linkedin.com/in/satyanadella/`), relative paths (`in/satyanadella`), or raw slugs (`satyanadella`).
- 🌐 **Production & Container Ready**: Multi-stage lightweight `Dockerfile`, `docker-compose.yml`, and public HTTPS deployment configuration.
- 🧪 **100% Test Coverage**: Full suite of 22 unit and integration tests with `pytest`.

---

## 🛠️ Tech Stack & Tools Used

| Category | Tool / Technology | Description |
| :--- | :--- | :--- |
| **Language** | **Python (3.9+)** | Core programming language |
| **Framework** | **FastAPI** | Modern, high-performance async REST API framework |
| **ASGI Server** | **Uvicorn** | High-speed production ASGI server |
| **Async HTTP Client** | **HTTPX** | Non-blocking async HTTP client for Voyager/Dash requests |
| **Data Validation** | **Pydantic v2** & **pydantic-settings** | Data schemas, serialization, and settings management |
| **Testing Framework** | **Pytest** & **pytest-asyncio** | Comprehensive unit & integration testing (22/22 passing) |
| **Containerization** | **Docker** & **Docker Compose** | Multi-stage lightweight container packaging |
| **Cloud Hosting** | **Render** | Production public hosting with automated HTTPS/SSL |
| **AI Tool Used** | **Google Antigravity** *(Gemini 3.7 Flash)* | AI pair programming agent for architecture, implementation, and testing |
| **Target Protocol** | **LinkedIn Voyager & Dash APIs** | Rest.li 2.0 reverse-engineered internal endpoints |

---

## 🏗️ Architecture & Approach

```
┌─────────────────────────────────────────────────────────┐
│                   Client HTTP Request                   │
│      GET / POST /api/v1/profile?url=https://...         │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│                   FastAPI Application                   │
│  - URL Normalization & Slug Extraction                  │
│  - Optional Header/Payload Credentials Fallback         │
│  - Error Handling & Status Code Mapping                 │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│                  Async LinkedInClient                   │
│  - Browser Header Emulation (RestLi 2.0, Client Hints)  │
│  - CSRF Token Formatting & Session Verification         │
│  - Retry with Exponential Backoff                       │
└────────────────────────────┬────────────────────────────┘
                             │
             HTTPS GET to LinkedIn Dash API
 (/voyager/api/identity/dash/profiles?q=memberIdentity&...)
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│                      Parser Engine                      │
│  - Heterogeneous Dash Entity Normalizer                 │
│  - VectorImage Resolution (Max Quality Artifact URL)    │
│  - TimePeriod & Date Range Normalization                │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│               Clean Structured Profile JSON             │
└─────────────────────────────────────────────────────────┘
```

For detailed protocol specifications, headers, and anti-detection strategies, see [docs/architecture.md](docs/architecture.md).

---

## 📡 Live API Usage Examples

### 1. GET Request (Hosted Public API)
```bash
curl -X GET "https://linkedinprofileapi-jaug.onrender.com/api/v1/profile?url=https://www.linkedin.com/in/satyanadella"
```

### 2. POST Request (JSON Payload)
```bash
curl -X POST "https://linkedinprofileapi-jaug.onrender.com/api/v1/profile" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.linkedin.com/in/williamhgates"
  }'
```

### 3. Bring Your Own Credentials (BYOC via Headers)
```bash
curl -X GET "https://linkedinprofileapi-jaug.onrender.com/api/v1/profile?url=https://www.linkedin.com/in/williamhgates" \
  -H "X-LinkedIn-Li-At: AQEDATLalfcD-52WAAABoEydyRgAAAGgcKpNGFYAc6hvyvYQjVOfqE_eORPMFTwP_l5kKXRJf1JuEluX6iVs4cwU3usVbs4XbygxZfWmoIGM3QPXBmLitp55ysqU7In4ztVWTrum67iuvGEIV1nAQ7go" \
  -H "X-LinkedIn-JSessionId: ajax:8632967976424957115"
```

### 4. Python Client Example (`httpx`)
```python
import httpx

response = httpx.get(
    "https://linkedinprofileapi-jaug.onrender.com/api/v1/profile",
    params={"url": "https://www.linkedin.com/in/satyanadella"}
)

data = response.json()
print("Status:", data["status_code"])
print("Full Name:", data["data"]["full_name"])
print("Headline:", data["data"]["headline"])
print("Experience Count:", len(data["data"]["experience"]))
```

---

## 📋 Response Schema Sample

```json
{
  "success": true,
  "status_code": 200,
  "message": "Successfully extracted profile for 'satyanadella'.",
  "timestamp": "2026-08-29T08:15:14.847334+00:00",
  "data": {
    "vanity_name": "satyanadella",
    "profile_url": "https://www.linkedin.com/in/satyanadella",
    "entity_urn": "urn:li:fsd_profile:ACoAAAEkwwAB9KEc2TrQgOLEQ-vzRyZeCDyc6DQ",
    "first_name": "Satya",
    "last_name": "Nadella",
    "full_name": "Satya Nadella",
    "headline": "Chairman and CEO at Microsoft",
    "about": "As chairman and CEO of Microsoft, I define my mission and that of my company as empowering every person and every organization on the planet to achieve more.",
    "industry_name": null,
    "location": {
      "location_name": null,
      "geo_country_name": null,
      "geo_country_urn": null,
      "geo_location_urn": null,
      "postal_code": null
    },
    "birth_date": null,
    "profile_picture": null,
    "background_cover_picture": null,
    "experience": [
      {
        "company_name": "Microsoft",
        "company_urn": "urn:li:fsd_company:1035",
        "company_logo_url": null,
        "title": "Chairman and CEO",
        "location_name": "Greater Seattle Area",
        "employment_type": null,
        "date_range": {
          "start_month": 2,
          "start_year": 2014,
          "end_month": null,
          "end_year": null,
          "start_date_formatted": "Feb 2014",
          "end_date_formatted": "Present"
        },
        "is_current": true,
        "description": null
      }
    ],
    "education": [
      {
        "school_name": "University of Chicago",
        "school_urn": "urn:li:fsd_school:18315",
        "school_logo_url": null,
        "degree_name": "Master of Business Administration - MBA",
        "field_of_study": null,
        "grade": null,
        "date_range": {
          "start_month": null,
          "start_year": 1994,
          "end_month": null,
          "end_year": 1996,
          "start_date_formatted": "1994",
          "end_date_formatted": "1996"
        },
        "activities": null,
        "description": null
      }
    ],
    "skills": [
      {
        "name": "Cloud Computing",
        "endorsements_count": 0
      }
    ],
    "certifications": [],
    "languages": [],
    "volunteer_experience": [],
    "honors_awards": [],
    "projects": [],
    "publications": []
  }
}
```

---

## 🚀 Local Setup & Installation

### Step 1: Clone Repository
```bash
git clone https://github.com/your-username/linkedin-profile-api.git
cd linkedin-profile-api
```

### Step 2: Configure Environment
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Add your session cookies:
```ini
LINKEDIN_LI_AT="AQEDASt..."
LINKEDIN_JSESSIONID="ajax:1234567890123456789"
PORT=8000
```

> **How to get your cookies:**
> 1. Log into [linkedin.com](https://www.linkedin.com) in your browser.
> 2. Open Developer Tools (`F12` / `Cmd + Option + I`).
> 3. Go to **Application** (Chrome) / **Storage** (Firefox) ➔ **Cookies** ➔ `https://www.linkedin.com`.
> 4. Copy the values of `li_at` and `JSESSIONID` into `.env`.

### Step 3: Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🐳 Running with Docker

```bash
# Docker Compose
docker compose up -d

# Or Docker CLI
docker build -t linkedin-profile-api .
docker run -d -p 8000:8000 --env-file .env --name linkedin-api linkedin-profile-api
```

---

## 🧪 Running Automated Tests

Run the full pytest test suite:
```bash
pytest tests/ -v
```

---

## 🌐 Cloud Deployment Options

Step-by-step guides for deploying to **Render, Railway, Fly.io, or VPS with Caddy/Let's Encrypt** are available in [docs/deployment.md](docs/deployment.md).

---

## ⚠️ Known Limitations & Best Practices

1. **Session Cookie Lifespan**:
   - LinkedIn `li_at` cookies typically remain valid for up to 1 year or until you click "Sign Out" in that browser session. If invalidated, update the `.env` / Render environment variable.
2. **Account Rate Limits**:
   - Free LinkedIn accounts can view ~500–1,000 profiles per 24-hour window.
   - *Best Practice*: For high throughput, use rotating proxy IPs (`PROXY_URL` in `.env`) or a pool of accounts.
3. **Private Profiles**:
   - Profiles restricted to 1st-degree connections only or set to hidden return HTTP 404 (`PROFILE_NOT_FOUND`).
4. **Anti-Bot Challenges**:
   - If LinkedIn detects rapid anomalous traffic patterns from unmasked datacenter IPs, it may return HTTP 403 (`CHALLENGE_REQUIRED`). Distribute load or route through residential proxies.

---

## 📄 License

Distributed under the [MIT License](LICENSE).
