# Implementation Plan: EAM Asset Management

**Branch**: `001-eam-asset-management` | **Date**: 2026-03-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-eam-asset-management/spec.md`

## Summary

Industrial Enterprise Asset Management (EAM) system: a full-stack web application
(FastAPI backend + React frontend + Capacitor mobile app) for managing physical
plant assets across a multi-plant organization. Covers hierarchical asset registry,
preventive and corrective maintenance work orders, reliability KPIs (MTBF/MTTR),
email alerting, and ISO 55000 / ISO 14224 compliant audit trails, with RBAC for
three roles (Administrator, Técnico, Auditor).

## Technical Context

**Language/Version**: Python 3.12 (backend), TypeScript 5.x / Node 20 (frontend & mobile)
**Primary Dependencies**: FastAPI 0.111+, SQLAlchemy 2.x (async), React 18+, Capacitor 6+
**Storage**: PostgreSQL 15+ (primary), Redis (Celery broker/result backend)
**Testing**: pytest + httpx (backend), Vitest + React Testing Library (frontend)
**Target Platform**: Linux server (backend API), modern browsers (web frontend), Android & iOS via Capacitor (mobile)
**Project Type**: web-service (API) + web-app (SPA) + mobile-app (Capacitor hybrid)
**Performance Goals**: Asset lookup ≤ 30 s (SC-002 UX), API p95 ≤ 500 ms for dashboard aggregation, KPI computation ≤ 5 s for 1-year history
**Constraints**: Online-only mobile (no offline sync); single-company multi-plant; soft-delete only for assets with history
**Scale/Scope**: ~1 000 assets/plant, ~10 000 work orders/year, tens of concurrent users

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|---|---|---|
| I. Spec-Driven Development | ✅ PASS | Spec, clarifications, research, plan all present before implementation |
| II. Tooling & CLI First | ✅ PASS | Using `/speckit.*` commands throughout; Alembic for migrations, Celery for task queue |
| III. Test-First & Safety | ✅ PASS | pytest (backend), Vitest (frontend) required; contract tests for API endpoints; CI must remain green |
| IV. Templates as Source of Truth | ✅ PASS | plan.md derived from plan-template.md; no divergence |
| V. Simplicity, Performance & UX | ✅ PASS | No Casbin (overkill for 3 roles), no offline sync (not needed), gantt-task-react (MIT, ~50 KB) |

**No gate violations. Proceed.**

## Project Structure

### Documentation (this feature)

```text
specs/001-eam-asset-management/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   ├── assets-api.md
│   ├── work-orders-api.md
│   ├── maintenance-plans-api.md
│   ├── kpi-api.md
│   └── auth-api.md
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── core/
│   │   ├── config.py          # Settings (env vars, DB URL, JWT secret)
│   │   └── database.py        # Async SQLAlchemy engine & session factory
│   ├── models/
│   │   ├── asset.py           # Asset, AssetFamily, DynamicAttribute
│   │   ├── work_order.py      # WorkOrder, FailureMode, WorkOrderStep
│   │   ├── maintenance.py     # MaintenancePlan, MaintenanceTrigger
│   │   ├── inventory.py       # Repuesto, BOMItem, StockAlert
│   │   ├── user.py            # User, Role enum
│   │   └── mixins.py          # AuditMixin (created_at/by, updated_at/by)
│   ├── services/
│   │   ├── asset_service.py
│   │   ├── work_order_service.py
│   │   ├── maintenance_service.py
│   │   ├── kpi_service.py     # MTBF/MTTR via LAG() window functions
│   │   ├── alert_service.py   # Alert detection & email dispatch
│   │   └── report_service.py  # Cost reports, availability dashboard
│   ├── api/
│   │   ├── assets.py
│   │   ├── work_orders.py
│   │   ├── maintenance_plans.py
│   │   ├── inventory.py
│   │   ├── kpi.py
│   │   ├── reports.py
│   │   └── auth.py
│   ├── dependencies/
│   │   └── auth.py            # require_admin, require_tech, require_any_role
│   └── tasks/
│       └── alerts.py          # Celery tasks: alert detection, email send
├── migrations/                # Alembic migration scripts
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/              # OpenAPI contract validation
└── pyproject.toml

frontend/
├── src/
│   ├── components/
│   │   ├── asset-tree/        # Hierarchical asset browser
│   │   ├── work-order/        # WO form, status board
│   │   ├── maintenance/       # Plan config, Gantt schedule
│   │   ├── kpi/               # MTBF/MTTR tiles, availability chart
│   │   └── shared/            # Layout, nav, alerts
│   ├── pages/
│   │   ├── AssetsPage.tsx
│   │   ├── WorkOrdersPage.tsx
│   │   ├── MaintenancePage.tsx
│   │   ├── DashboardPage.tsx
│   │   └── ReportsPage.tsx
│   ├── services/
│   │   └── api/               # Typed fetch wrappers per domain
│   └── hooks/                 # React Query hooks per entity
├── tests/
└── package.json

mobile/
├── src/                       # Shared with frontend (symlink or monorepo)
├── android/
├── ios/
└── capacitor.config.ts        # Points to backend API URL
```

**Structure Decision**: Web application layout (Option 2: backend + frontend) extended
with a Capacitor mobile wrapper (`mobile/`). The mobile app shares the React SPA
codebase; Capacitor plugins overlay native QR and NFC access on top of the web layer.

## Complexity Tracking

> No constitution violations detected. Table not applicable.

---

## Phase 0 Research Summary

All unknowns resolved. See [research.md](./research.md) for full rationale.

| Unknown | Resolution |
|---|---|
| Backend framework | FastAPI + SQLAlchemy 2.x |
| Mobile QR/NFC | Capacitor hybrid (native plugins) |
| RBAC library | Native FastAPI Depends() + Role enum |
| Audit trail | SQLAlchemy-Continuum + AuditMixin |
| MTBF/MTTR algorithm | PostgreSQL LAG() window function |
| Gantt library | gantt-task-react (MIT) |
| Email dispatch | fastapi-mail + Celery + Redis |

---

## Phase 1 Artifacts

- [data-model.md](./data-model.md) — Entity definitions, fields, relationships, state machines
- [quickstart.md](./quickstart.md) — Local dev setup
- [contracts/](./contracts/) — API endpoint contracts per domain
