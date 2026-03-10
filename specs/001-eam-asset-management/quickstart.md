# Quickstart: EAM Asset Management — Local Development

**Prerequisites**: Python 3.12, Node.js 20, Docker (for PostgreSQL + Redis)

---

## 1. Clone and navigate

```bash
git clone <repo> && cd spec-kit
git checkout 001-eam-asset-management
```

---

## 2. Start infrastructure

```bash
docker compose -f docker-compose.dev.yml up -d
# Starts: PostgreSQL 15 on :5432, Redis on :6379
```

---

## 3. Backend setup

```bash
cd backend

# Create virtual environment
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Configure environment
cp .env.example .env
# Edit .env: set DATABASE_URL, REDIS_URL, JWT_SECRET, MAIL_USERNAME, MAIL_PASSWORD

# Run migrations
alembic upgrade head

# Seed default admin user
python -m src.scripts.seed

# Start API server
uvicorn src.main:app --reload --port 8000
```

API available at: `http://localhost:8000`
Interactive docs: `http://localhost:8000/docs`

---

## 4. Start Celery worker (alerts & email)

```bash
# In a separate terminal (backend venv activated)
celery -A src.tasks.celery_app worker --loglevel=info

# Alert detection runs as a periodic task (Celery Beat):
celery -A src.tasks.celery_app beat --loglevel=info
```

---

## 5. Frontend setup

```bash
cd frontend

npm install

# Configure API base URL
cp .env.example .env.local
# Set VITE_API_URL=http://localhost:8000/api/v1

npm run dev
# Web app at http://localhost:5173
```

---

## 6. Run tests

```bash
# Backend
cd backend && pytest

# Frontend
cd frontend && npm run test
```

---

## 7. Mobile (Capacitor) — optional

```bash
cd mobile

npm install

# Build web assets first
cd ../frontend && npm run build && cp -r dist ../mobile/www

cd ../mobile

# Android (requires Android Studio)
npx cap sync android
npx cap open android

# iOS (requires Xcode, macOS only)
npx cap sync ios
npx cap open ios
```

---

## Default credentials (seeded)

| Role | Email | Password |
|---|---|---|
| Administrator | admin@eam.local | changeme123 |
| Technician | tech@eam.local | changeme123 |
| Auditor | auditor@eam.local | changeme123 |

**Change all passwords before deploying to any shared environment.**
