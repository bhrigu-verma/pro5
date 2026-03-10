# 🚀 ParikshaMitra – Deployment Guide

---

## 1. Local Development (Quick Start)

### Backend

```bash
# 1. Clone & enter project
cd pro5

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Configure environment
cp .env.example .env
# Edit .env to add OPENAI_API_KEY for AI features

# 5. Run the server
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

- **API**: http://localhost:8000
- **Swagger docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Database**: Auto-created at `./pariksha_mitra.db` (SQLite)
- **Syllabus**: Auto-seeded with 41 UPSC topics on first startup

### Frontend

```bash
cd frontend
npm install
npm run dev
```

- **App**: http://localhost:5173
- **Proxy**: Vite dev server proxies `/api` → `localhost:8000`

### Run Tests

```bash
# From project root
pytest tests/ -v

# Or run individual test files
pytest tests/test_api.py -v
```

---

## 2. Docker Compose

```bash
# Build and start all services
docker compose up --build

# Run in background
docker compose up -d --build

# View logs
docker compose logs -f api

# Stop
docker compose down
```

**Services started:**
| Service | Port | Description |
|---------|------|-------------|
| `api` | 8000 | FastAPI backend |
| `db` (future) | 5432 | PostgreSQL |
| `redis` (future) | 6379 | Session/queue cache |

---

## 3. Environment Variables

Create a `.env` file in the project root (or set these as system env vars):

```env
# ── Database ──────────────────────────────────────────
DATABASE_URL=sqlite:///./pariksha_mitra.db
# For production:
# DATABASE_URL=postgresql://user:password@host:5432/pariksha_mitra

# ── Auth / Security ──────────────────────────────────
SECRET_KEY=your-random-64-char-string-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
REFRESH_TOKEN_EXPIRE_MINUTES=43200

# ── LLM (OpenAI) ─────────────────────────────────────
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.4
LLM_MAX_TOKENS=2048

# ── CORS ──────────────────────────────────────────────
CORS_ORIGINS=["http://localhost:5173","http://localhost:3000","https://yourdomain.com"]

# ── Business ──────────────────────────────────────────
FREE_TIER_DAILY_QUESTIONS=30
SUBSCRIPTION_MONTHLY_INR=299
SUBSCRIPTION_YEARLY_INR=2499
```

### Important Notes
- **`SECRET_KEY`**: Generate with `python -c "import secrets; print(secrets.token_hex(32))"`
- **`OPENAI_API_KEY`**: Leave empty for heuristic-only mode (all features work without it)
- **`DATABASE_URL`**: SQLite for dev, PostgreSQL for production

---

## 4. Production Deployment

### Option A: Render / Railway / Fly.io

```bash
# 1. Set environment variables in dashboard
# 2. Set build command:
pip install -r requirements.txt

# 3. Set start command:
uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT

# 4. Set DATABASE_URL to managed PostgreSQL
```

### Option B: AWS EC2 / DigitalOcean

```bash
# 1. Install dependencies
sudo apt update && sudo apt install python3.11 python3.11-venv nginx certbot

# 2. Clone repo and set up venv
git clone <repo-url> /opt/pariksha-mitra
cd /opt/pariksha-mitra
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Create systemd service
sudo tee /etc/systemd/system/pariksha.service << 'EOF'
[Unit]
Description=ParikshaMitra API
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/pariksha-mitra
Environment="PATH=/opt/pariksha-mitra/.venv/bin"
EnvironmentFile=/opt/pariksha-mitra/.env
ExecStart=/opt/pariksha-mitra/.venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable pariksha && sudo systemctl start pariksha

# 4. Nginx reverse proxy
sudo tee /etc/nginx/sites-available/pariksha << 'EOF'
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Frontend static files (after build)
    location /app {
        alias /opt/pariksha-mitra/frontend/dist;
        try_files $uri /app/index.html;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/pariksha /etc/nginx/sites-enabled/
sudo systemctl reload nginx

# 5. SSL with Let's Encrypt
sudo certbot --nginx -d yourdomain.com
```

### Option C: Docker on any VPS

```bash
# 1. Build production image
docker build -t pariksha-mitra .

# 2. Run with environment variables
docker run -d \
  --name pariksha \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@db:5432/pariksha \
  -e SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))") \
  -e OPENAI_API_KEY=sk-... \
  pariksha-mitra
```

---

## 5. Frontend Build & Deployment

```bash
cd frontend

# Build for production
npm run build

# Output directory: frontend/dist/
# Serve via nginx, Vercel, Netlify, or CloudFront
```

**Vite build configuration** already includes API proxy. For production, configure the `VITE_API_URL` environment variable or update `api.ts` baseURL.

---

## 6. Production Checklist

### Security
- [ ] Change `SECRET_KEY` to a random 64-character string
- [ ] Set `DEBUG=false`
- [ ] Enable HTTPS (SSL/TLS)
- [ ] Restrict `CORS_ORIGINS` to your domain only
- [ ] Add rate limiting (e.g., slowapi or nginx)
- [ ] Set up database backups

### Database
- [ ] Switch to PostgreSQL
- [ ] Set up Alembic for schema migrations
- [ ] Enable connection pooling (PgBouncer)
- [ ] Configure automated backups

### Monitoring
- [ ] Set up application logging (structured JSON)
- [ ] Add health check monitoring
- [ ] Configure error tracking (Sentry)
- [ ] Set up uptime monitoring

### Performance
- [ ] Add Redis for session caching
- [ ] Enable response caching for syllabus/CA endpoints
- [ ] Set up CDN for frontend static assets
- [ ] Configure multiple Uvicorn workers (`--workers 4`)

### CI/CD
- [ ] Set up GitHub Actions for automated testing
- [ ] Configure auto-deploy on push to main
- [ ] Add pre-commit hooks for linting

---

## 7. Scaling Considerations

| Component | Current | Production Recommendation |
|-----------|---------|--------------------------|
| Database | SQLite | PostgreSQL with replicas |
| Cache | None | Redis for sessions + caching |
| Workers | 1 (reload) | 4+ Uvicorn workers |
| LLM calls | Synchronous | Background queue (Celery/RQ) |
| File storage | Local | S3/CloudFront for assets |
| Search | SQL LIKE | Elasticsearch for syllabus search |
| Scheduler | None | Celery Beat for daily CA pipeline |
