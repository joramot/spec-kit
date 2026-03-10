# Research: EAM Asset Management

**Feature**: `001-eam-asset-management` | **Date**: 2026-03-09

## Decision 1: Backend Framework

**Decision**: FastAPI 0.111+ with SQLAlchemy 2.x (async)

**Rationale**: FastAPI handles concurrent dashboard aggregation requests (asset status + open work orders + KPI tiles per page load) without thread contention. SQLAlchemy's expression language supports the complex joins required for MTBF/MTTR analytics and ISO 55000 compliance queries better than Django ORM abstractions. `SQLAlchemy-Continuum` provides session-level audit capture (safer than signal-based approaches for compliance contexts).

**Alternatives considered**:
- Django REST Framework: Superior admin UI and built-in auth, but synchronous ORM is a liability for concurrent dashboard reads; `django-simple-history` misses bulk updates unless explicitly handled. Rejected because the EAM system has a custom React frontend, making Django's admin advantage irrelevant.

**Stack**:
| Layer | Choice |
|---|---|
| Framework | FastAPI 0.111+ |
| ORM | SQLAlchemy 2.x (async) |
| DB driver | `asyncpg` |
| Migrations | Alembic |
| Validation | Pydantic v2 (built into FastAPI) |
| Auth | `fastapi-users` + `python-jose` (JWT) |
| RBAC | Native `Depends()` + Role enum (no Casbin) |
| Audit trail | `SQLAlchemy-Continuum` + `AuditMixin` |
| Task queue | Celery + Redis |
| Email | `fastapi-mail` + Celery task |
| KPI layer | Python service + PostgreSQL `LAG()` window functions |

---

## Decision 2: Frontend Framework

**Decision**: React 18+ with TypeScript, built with Vite

**Rationale**: React's ecosystem has the broadest support for the required components (tree views for asset hierarchy, dashboards, Gantt scheduling). TypeScript catches contract mismatches early with the auto-generated FastAPI OpenAPI schema.

**Alternatives considered**:
- Vue 3: Comparable capability but smaller ecosystem for enterprise dashboard components.
- Angular: Well-suited for enterprise but larger learning curve and slower iteration.

**Key libraries**:
| Concern | Library |
|---|---|
| Maintenance Gantt | `gantt-task-react` (MIT, year/month view, ~50 KB) |
| HTTP client | `axios` or native `fetch` with React Query |
| State management | React Query (server state) + Zustand (UI state) |
| UI components | TBD (shadcn/ui or Ant Design for dashboard components) |

**Rejected Gantt alternatives**:
- `@dhtmlx/trial-gantt`: Commercial license required for production.
- FullCalendar Timeline: Premium plugin needed for multi-resource Gantt view.
- `react-big-calendar`: No Gantt capability, calendar-only.

---

## Decision 3: Mobile Interface

**Decision**: Capacitor hybrid app (React web app wrapped in native shell)

**Rationale**: Pure PWA cannot support NFC on iOS (Web NFC API is Chrome-for-Android exclusive, no iOS roadmap). `BarcodeDetector` API is also unsupported on iOS Safari. Capacitor wraps the existing React web app unchanged; native plugins (`@capacitor-community/barcode-scanner`, `@capawesome-team/capacitor-nfc`) provide native camera and NFC on both Android and iOS. Deployment via MDM (Intune/Jamf) aligns with industrial fleet management practices.

**Alternatives considered**:
- Pure PWA with Web APIs: Blocked by iOS NFC impossibility and inconsistent BarcodeDetector support across industrial device MDM-pinned browser versions.
- PWA + zxing-js: Acceptable for QR-only Android-only fleets; rejected because NFC is a spec requirement (FR-015).
- React Native: Best native capability, but requires a separate JS codebase from the web app and adds native navigation complexity for an online-only use case.
- Flutter: Strongest performance on low-end hardware, but Dart codebase is entirely separate from existing web code.

**Native plugins**:
| Feature | Plugin |
|---|---|
| QR scanning | `@capacitor-community/barcode-scanner` |
| NFC reading | `@capawesome-team/capacitor-nfc` |
| Hardware scanner (Zebra/Honeywell) | Custom DataWedge intent plugin |

---

## Decision 4: Database

**Decision**: PostgreSQL 15+

**Rationale**: Relational model fits the hierarchical asset structure and work order lifecycle well. PostgreSQL provides JSONB for dynamic attribute storage (family-specific technical specs, FR-003), `LAG()` window functions for MTBF/MTTR analytics, row-level security for per-plant data segregation (FR-024), and BRIN indexes for audit trail timestamp columns.

**Alternatives considered**:
- MySQL/MariaDB: Lacks partial indexes and JSONB; window functions less ergonomic.
- MongoDB: JSONB attributes could benefit from document store, but relational integrity for BOM, work orders, and RBAC outweighs this.

---

## Decision 5: RBAC Design

**Decision**: Native FastAPI `Depends()` with Role enum — no Casbin

**Rationale**: The 3-role model (Administrator, Técnico, Auditor) is static and known at design time. Casbin adds policy file management, async adapter boilerplate, and cognitive overhead that is unjustified for a fixed role hierarchy. FastAPI dependency injection is explicit, testable, and zero-infrastructure.

**Role permission matrix**:
| Action | Administrator | Técnico | Auditor |
|---|---|---|---|
| Create/edit assets | ✅ | ❌ | ❌ |
| Create/update work orders | ✅ | ✅ | ❌ |
| Close work orders | ✅ | ✅ | ❌ |
| View all data & reports | ✅ | ✅ | ✅ |
| Manage users & roles | ✅ | ❌ | ❌ |
| Configure maintenance plans | ✅ | ❌ | ❌ |
| Download reports | ✅ | ✅ | ✅ |

---

## Decision 6: Audit Trail

**Decision**: `SQLAlchemy-Continuum` + `AuditMixin` columns

**Rationale**: ISO 55000 requires reconstructible asset state at any past point in time. `SQLAlchemy-Continuum` creates versioned shadow tables (`asset_version`, `work_order_version`) with before/after snapshots captured at the session level — safer than signal-based approaches that miss bulk operations. `AuditMixin` adds `created_at`, `updated_at`, `created_by`, `updated_by` to primary tables for fast last-editor queries without joins.

**Versioned entities**: Asset, WorkOrder, MaintenancePlan, Repuesto, BOMItem

---

## Decision 7: MTBF/MTTR Calculation

**Decision**: PostgreSQL `LAG()` window function + Python post-processing service

**Pattern**:
- **Failure event**: corrective work order `reported_at` (not `created_at`, not `started_at`)
- **Repair completion**: work order `completed_at` (not `closed_at`)
- **MTBF**: average uptime gap between consecutive `completed_at` → `reported_at` pairs per asset
- **MTTR**: average of `completed_at - reported_at` per corrective work order
- **Minimum threshold**: suppress KPI display if `failure_count < 3` (statistically misleading)
- **Exclusion**: `work_order_type NOT IN ('preventive', 'inspection')` before computing MTBF

---

## Decision 8: Email Notification Service

**Decision**: `fastapi-mail` with Celery + Redis for async dispatch

**Rationale**: Email alerts for warranty expiry and critical maintenance (FR-016) must not block API request cycles. Celery workers dispatch emails asynchronously; Redis serves as the broker. `fastapi-mail` supports SMTP, SendGrid, and AWS SES — concrete provider is deployment-environment dependent (no vendor lock-in at code level).

---

## Decision 9: Out-of-Scope Confirmations

The following were explicitly confirmed out of scope during clarification:

| Item | Status |
|---|---|
| Multi-company (multi-tenant) isolation | Out of scope — single company, multi-plant only |
| Full offline mobile support | Out of scope — online-only with graceful degradation |
| Mobile push notifications | Out of scope — dashboard + email only |
| Hard deletion of assets with history | Not allowed — soft-deactivation enforced |
