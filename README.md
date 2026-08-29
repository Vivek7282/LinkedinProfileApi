<div align="center">

# 🚀 LinkedIn Profile Scraper API (FastAPI)

**A high-performance, reverse-engineered REST API that extracts full structured profile data from LinkedIn without using a browser.**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?style=flat&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12-blue.svg?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg?logo=docker&logoColor=white)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-Passing-brightgreen.svg)]()

</div>

---

## 📖 Overview

This API directly interacts with LinkedIn's internal **Voyager** and **Dash** REST endpoints to fetch rich profile data given a LinkedIn profile URL or public vanity username.

### ✨ Key Features
- ⚡ **Pure Reverse-Engineered HTTP**: Directly hits internal LinkedIn Voyager endpoints using asynchronous HTTP requests (`httpx`). **Zero browser automation overhead** (no Puppeteer, Selenium, or Playwright).
- 🧩 **Complete Profile Data Extraction**: Extracts **Name, Headline, About/Bio, Location, Work Experience, Education, Skills, Certifications, Languages, Volunteer Work, Honors, Projects, Publications, and High-Resolution Profile/Banner Pictures**.
- 🛡️ **Zero Secret Leaks**: Configured strictly via environment variables (`.env`), keeping credentials completely out of source control.
- 🔒 **Bearer Token Protection**: Optional API key authentication to safeguard your publicly hosted instance.
- 🔄 **Smart URL Normalization**: Supports full URLs (`https://www.linkedin.com/in/satyanadella/`), relative paths (`in/satyanadella`), or raw vanity slugs (`satyanadella`).
- 🌐 **Public HTTPS Deployment Ready**: Includes production Dockerfiles, `docker-compose`, and configuration guides for **Railway, Render, Fly.io, and VPS with Caddy SSL**.
- 🧪 **100% Test Coverage**: Complete unit and integration test suite using `pytest`.

---

## 🏗️ Architecture & Approach

```
┌───────────────────────────────┐
│     Client HTTP Request       │
│  (GET / POST /api/v1/profile) │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│      FastAPI Controller       │
│  - Bearer Token Auth          │
│  - URL Vanity Name Extraction │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│      Async LinkedInClient     │
│  - Browser Header Emulation   │
│  - CSRF Token & Cookie Auth   │
│  - Retry & Backoff Logic      │
└───────────────┬───────────────┘
                │
        HTTP GET to Voyager API
        (/voyager/api/identity/profiles/{public_id}/profileView)
                │
                ▼
┌───────────────────────────────┐
│         Parser Engine         │
│  - Profile Normalization      │
│  - VectorImage URL Resolution │
│  - Date Range Formatting      │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│   Structured JSON Response    │
└───────────────────────────────┘
```

For full details on endpoint mechanics, headers, and anti-detection strategies, see [docs/architecture.md](docs/architecture.md).

---

## 📋 Response Schema Design

The response schema is formatted into a clean, strongly typed JSON structure:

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
        {"width": 100, "height": 100, "url": "https://media.licdn.com/dms/image/D5603AQFv/small.jpg"},
        {"width": 400, "height": 400, "url": "https://media.licdn.com/dms/image/D5603AQFv/large.jpg"}
      ]
    },
    "background_cover_picture": {
      "original_url": "https://media.licdn.com/dms/image/D5616AQ/banner.jpg",
      "artifacts": [
        {"width": 800, "height": 200, "url": "https://media.licdn.com/dms/image/D5616AQ/banner.jpg"}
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
      {"name": "Philanthropy", "endorsements_count": 999},
      {"name": "Software Development", "endorsements_count": 500}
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
      {"name": "English", "proficiency": "Native or bilingual proficiency"}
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

## 🚀 Quick Start & Setup

### Prerequisites
- Python 3.9+ (or Docker)
- A LinkedIn account session cookie (`li_at` and `JSESSIONID`)

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/linkedin-profile-api.git
cd linkedin-profile-api
```

### Step 2: Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

#### How to Obtain Your LinkedIn Session Cookies:
1. Open Google Chrome or Firefox and log into [LinkedIn](https://www.linkedin.com).
2. Open Developer Tools (`F12` or `Cmd+Option+I` on Mac).
3. Navigate to **Application** (Chrome) / **Storage** (Firefox) -> **Cookies** -> `https://www.linkedin.com`.
4. Copy the value of the `li_at` cookie and paste it into `.env`.
5. Copy the value of the `JSESSIONID` cookie (e.g. `ajax:1234567890123456789`) and paste it into `.env`.

Example `.env`:
```ini
LINKEDIN_LI_AT="AQEDASt0123456789abcdef..."
LINKEDIN_JSESSIONID="ajax:1234567890123456789"
API_BEARER_TOKEN=""
PORT=8000
```

### Step 3: Install Dependencies and Run Locally
```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The interactive API documentation is now available at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🐳 Running with Docker

### Using Docker Compose (Recommended)
```bash
docker compose up -d
```

### Using Docker CLI
```bash
docker build -t linkedin-profile-api .
docker run -d -p 8000:8000 --env-file .env --name linkedin-api linkedin-profile-api
```

---

## 📡 API Usage Examples

### Mode 1: Using Hosted Backend Credentials (Zero Client Setup)
When the API is hosted publicly, requests use the server's configured backend session. Callers only need to pass the profile URL:

#### 1. GET Request
```bash
curl -X GET "http://localhost:8000/api/v1/profile?url=https://www.linkedin.com/in/williamhgates"
```

#### 2. POST Request
```bash
curl -X POST "http://localhost:8000/api/v1/profile" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.linkedin.com/in/satyanadella"
  }'
```

---

### Mode 2: Bring Your Own Credentials (BYOC)
Users can supply their own LinkedIn session cookies on a per-request basis to avoid shared rate limits:

#### 1. Via Request Headers (GET or POST)
```bash
curl -X GET "http://localhost:8000/api/v1/profile?url=https://www.linkedin.com/in/williamhgates" \
  -H "X-LinkedIn-Li-At: AQED..." \
  -H "X-LinkedIn-JSessionId: ajax:1234567890123456789"
```

#### 2. Via JSON Payload (POST)
```bash
curl -X POST "http://localhost:8000/api/v1/profile" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.linkedin.com/in/williamhgates",
    "li_at": "AQED...",
    "jsessionid": "ajax:1234567890123456789"
  }'
```

---

### 3. Python Client Example (`httpx`)
```python
import httpx

# Query public API using server's backend session
response = httpx.get(
    "http://localhost:8000/api/v1/profile",
    params={"url": "https://www.linkedin.com/in/williamhgates"}
)
data = response.json()
print("Name:", data["data"]["full_name"])
print("Headline:", data["data"]["headline"])
```

---

## 🧪 Running Automated Tests

Run the full pytest suite:
```bash
pytest tests/ -v
```

---

## 🌐 Public HTTPS Deployment

Detailed deployment walkthroughs for **Railway, Render, Fly.io, and Self-Hosted Docker + Caddy** are provided in [docs/deployment.md](docs/deployment.md).

---

## ⚠️ Known Limitations & Best Practices

1. **Session Cookie Expiration**:
   - LinkedIn `li_at` session cookies typically remain active for up to 1 year or until you explicitly log out on the corresponding browser. If invalidated, update the `.env` file with a fresh cookie.
2. **Account Rate Limits**:
   - LinkedIn limits how many profiles a single account can view within a 24-hour window (typically ~500 to 1,000 requests/day for standard free accounts).
   - *Recommendation*: For high-scale enterprise workloads, use a pool of accounts or a residential proxy (`PROXY_URL` in `.env`).
3. **Private Profiles**:
   - If a member has set their profile visibility to private or restricted to 1st-degree connections only, LinkedIn's API will return 404 (`PROFILE_NOT_FOUND`).
4. **Anti-Bot Checkpoints**:
   - If LinkedIn detects irregular high-volume patterns from an unmasked datacenter IP, it may trigger a checkpoint challenge (HTTP 403 / `CHALLENGE_REQUIRED`). Rotate IPs or use residential proxies to mitigate this.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

