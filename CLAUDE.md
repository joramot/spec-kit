# EAM Asset Management Development Guidelines

Auto-generated from feature plan. Last updated: 2026-03-09

## Active Technologies

| Layer | Technology |
|---|---|
| Backend language | Python 3.12 |
| Backend framework | FastAPI 0.111+ |
| ORM | SQLAlchemy 2.x (async) |
| DB driver | asyncpg |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Auth | fastapi-users + python-jose (JWT) |
| RBAC | Native FastAPI Depends() + Role enum |
| Audit trail | SQLAlchemy-Continuum + AuditMixin |
| Task queue | Celery + Redis |
| Email | fastapi-mail + Celery |
| Database | PostgreSQL 15+ |
| Cache/broker | Redis |
| Frontend language | TypeScript 5.x |
| Frontend framework | React 18+ |
| Frontend build | Vite |
| Gantt scheduling | gantt-task-react (MIT) |
| Mobile | Capacitor 6+ (hybrid, wraps React SPA) |
| QR scanning | @capacitor-community/barcode-scanner |
| NFC | @capawesome-team/capacitor-nfc |
| Backend testing | pytest + httpx |
| Frontend testing | Vitest + React Testing Library |

## Project Structure

```text
backend/
├── src/
│   ├── core/        # Config, DB session
│   ├── models/      # SQLAlchemy models + AuditMixin
│   ├── services/    # Business logic (KPI, alerts, reports)
│   ├── api/         # FastAPI routers
│   ├── dependencies/# Auth/RBAC Depends()
│   └── tasks/       # Celery tasks
├── migrations/      # Alembic scripts
└── tests/

frontend/
├── src/
│   ├── components/  # Asset tree, WO board, Gantt, KPI tiles
│   ├── pages/
│   ├── services/    # API client (typed fetch wrappers)
│   └── hooks/       # React Query hooks
└── tests/

mobile/
├── android/
├── ios/
└── capacitor.config.ts
```

## Commands

```bash
# Backend — run API
uvicorn src.main:app --reload --port 8000

# Backend — run migrations
alembic upgrade head

# Backend — run tests
pytest

# Frontend — dev server
npm run dev

# Frontend — run tests
npm run test

# Celery worker
celery -A src.tasks.celery_app worker --loglevel=info

# Celery beat (scheduled alert detection)
celery -A src.tasks.celery_app beat --loglevel=info

# Mobile — sync and open Android
npx cap sync android && npx cap open android
```

## Code Style

- **Python**: Black formatter, isort imports, type annotations on all public functions.
- **TypeScript**: ESLint + Prettier, strict mode enabled.
- **SQL**: Use SQLAlchemy expression language; avoid raw SQL except for window function KPI queries.
- **RBAC**: Always apply `require_admin`, `require_tech`, or `require_any_role` dependency on every router endpoint — no unprotected routes except `/auth/login`.
- **Audit**: Apply `AuditMixin` to all business entities; attach user context to SQLAlchemy-Continuum before any write operation.

## Recent Changes

- **001-eam-asset-management** (2026-03-09): Initial EAM system — asset hierarchy, work orders, maintenance plans, MTBF/MTTR KPIs, RBAC, audit trail, Capacitor mobile app.

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
