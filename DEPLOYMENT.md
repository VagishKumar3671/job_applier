# Deployment Guide — Free Hosting Stack

## Architecture (100% Free Tier)

| Layer | Service | Free Allowance |
|-------|---------|----------------|
| Database | **Supabase** | 500 MB, unlimited API calls |
| Cache / Celery broker | **Upstash Redis** | 10,000 req/day |
| FastAPI App | **Render.com** (Web Service) | 750 hrs/month |
| Celery Worker | **Render.com** (Background Worker) | 750 hrs/month |
| Email | **Gmail SMTP** (App Password) | 500 emails/day |
| CI/CD | **GitHub Actions** | Free for public repos |

---

## Step 1 — Supabase (Database)

1. Go to [supabase.com](https://supabase.com) → **New Project**.
2. Copy the **Project URL** and **anon/service_role key** from  
   `Settings → API`.
3. Copy the **direct connection string** from  
   `Settings → Database → URI` (use the `postgresql://...` URI).
4. Use that URI as `DATABASE_URL` in your `.env`.

Run migrations once you have the database running:

```bash
alembic upgrade head
```

---

## Step 2 — Upstash Redis (Celery Broker)

1. Go to [upstash.com](https://upstash.com) → **Create Database** → **Redis**.
2. Select the **Free** plan.
3. Copy the `REDIS_URL` (starts with `rediss://`) and paste into `.env`.

---

## Step 3 — Gmail SMTP

1. Enable **2-Step Verification** on your Google account.
2. Go to `Google Account → Security → App Passwords`.
3. Create an App Password for "Mail" and paste it into `.env` as `SMTP_PASSWORD`.

---

## Step 4 — Deploy to Render.com

### 4a. Push code to GitHub

```bash
git init && git add . && git commit -m "Initial commit"
git remote add origin https://github.com/<you>/<repo>.git
git push -u origin main
```

### 4b. Create the FastAPI Web Service

1. [render.com](https://render.com) → **New → Web Service**.
2. Connect your GitHub repo.
3. Settings:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt && playwright install chromium`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add all `.env` keys under **Environment Variables**.

### 4c. Create the Celery Background Worker

1. **New → Background Worker** on the same repo.
2. Settings:
   - **Build Command**: `pip install -r requirements.txt && playwright install chromium`
   - **Start Command**: `celery -A app.tasks.worker celery_app worker --beat --loglevel=info`
3. Add the same environment variables.

> **Tip**: The `--beat` flag runs the scheduler inside the same process, saving you a second dyno.

---

## Step 5 — Verify Everything

```bash
# Locally, with real Supabase + Upstash credentials
uvicorn app.main:app --reload

# Visit http://localhost:8000/docs for the interactive API
```

Check:
- `GET /` → `{"status": "healthy"}`
- `GET /jobs/` → returns job list
- `GET /preferences/` → returns user preferences
