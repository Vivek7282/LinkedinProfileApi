# Public HTTPS Deployment Guide

This guide covers deploying the **LinkedIn Profile API** publicly over HTTPS across cloud platforms (Render, Railway, Fly.io, or VPS with Docker & Caddy).

---

## 1. Quick Deploy: Railway

Railway offers automatic HTTPS out of the box.

1. Create an account on [Railway.app](https://railway.app).
2. Click **New Project** -> **Deploy from GitHub repo**.
3. Select your repository.
4. Under **Variables**, add:
   - `LINKEDIN_LI_AT` = `your_li_at_cookie`
   - `LINKEDIN_JSESSIONID` = `ajax:your_jsessionid`
   - `API_BEARER_TOKEN` = `your_secret_api_token` (optional)
   - `PORT` = `8000`
5. Go to **Settings** -> **Networking** -> **Generate Domain** to get your public HTTPS URL:
   `https://linkedin-profile-api.up.railway.app`

---

## 2. Quick Deploy: Render

1. Create an account on [Render.com](https://render.com).
2. Click **New +** -> **Web Service**.
3. Connect your GitHub repository.
4. Select **Docker** or **Python 3** environment:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Under **Environment Variables**, add:
   - `LINKEDIN_LI_AT` = `your_li_at_cookie`
   - `LINKEDIN_JSESSIONID` = `ajax:your_jsessionid`
   - `API_BEARER_TOKEN` = `your_secret_api_token` (optional)
6. Render automatically provisions a free SSL certificate for `https://<service-name>.onrender.com`.

---

## 3. Quick Deploy: Fly.io

1. Install Fly CLI:
   ```bash
   brew install flyctl
   ```
2. Authenticate and launch:
   ```bash
   fly launch
   ```
3. Set production secrets:
   ```bash
   fly secrets set LINKEDIN_LI_AT="your_cookie" LINKEDIN_JSESSIONID="ajax:your_token"
   ```
4. Deploy:
   ```bash
   fly deploy
   ```

---

## 4. Self-Hosted VPS (Docker + Caddy Automated HTTPS)

For deploying to your own Ubuntu / Debian server with automatic SSL via Let's Encrypt.

### Step 1: Clone and Configure
```bash
git clone https://github.com/your-username/linkedin-profile-api.git
cd linkedin-profile-api
cp .env.example .env
nano .env  # Enter your credentials and domain
```

### Step 2: Caddyfile (Reverse Proxy with SSL)
Create `Caddyfile` in the project root:
```caddy
api.yourdomain.com {
    reverse_proxy api:8000
}
```

### Step 3: Production Docker Compose
Create `docker-compose.prod.yml`:
```yaml
version: "3.9"

services:
  api:
    build: .
    restart: always
    env_file: .env
    expose:
      - "8000"

  caddy:
    image: caddy:2-alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile
      - caddy_data:/data
      - caddy_config:/config
    depends_on:
      - api

volumes:
  caddy_data:
  caddy_config:
```

### Step 4: Run
```bash
docker compose -f docker-compose.prod.yml up -d
```
Caddy will automatically generate and renew SSL certificates for `api.yourdomain.com`.

---

## Production Security Checklist

- [ ] Ensure `.env` is NOT committed to Git.
- [ ] Set `API_BEARER_TOKEN` to protect against unauthorized public abuse.
- [ ] Restrict `CORS_ORIGINS` to trusted frontend domains if embedding in web applications.
- [ ] If querying high volumes of profiles, configure `PROXY_URL` with rotating residential proxies to distribute IP load.

