# Tasks: EAM Asset Management

**Input**: Design documents from `/specs/001-eam-asset-management/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅, quickstart.md ✅

**Tests**: Not included (not explicitly requested in spec.md). Add test tasks via `/speckit.tasks` with TDD flag if needed.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no incomplete-task dependencies)
- **[Story]**: Which user story this task belongs to ([US1], [US2], [US3])
- Exact file paths included in all descriptions

## Path Conventions

Web application layout: `backend/src/`, `frontend/src/`, `mobile/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create directory skeleton, initialize toolchains, configure dev environment.

- [x] T001 Create directory structure (backend/, frontend/, mobile/) per plan.md project structure
- [x] T002 Initialize Python backend project with all dependencies (FastAPI 0.111+, SQLAlchemy 2.x, asyncpg, fastapi-users, SQLAlchemy-Continuum, Alembic, Celery, fastapi-mail, pydantic-settings, python-jose, passlib) in backend/pyproject.toml
- [x] T003 [P] Initialize React 18 + TypeScript frontend with Vite, React Router, React Query, Zustand, Axios in frontend/package.json and frontend/vite.config.ts
- [x] T004 [P] Initialize Capacitor 6 mobile wrapper with Android and iOS platforms in mobile/capacitor.config.ts
- [x] T005 [P] Create Docker Compose dev environment (PostgreSQL 15 on :5432, Redis on :6379) in docker-compose.dev.yml
- [x] T006 [P] Configure Python code quality tools (black, isort, ruff) in backend/pyproject.toml [tool.black], [tool.isort], [tool.ruff] sections
- [x] T007 [P] Configure frontend linting and formatting (ESLint + typescript-eslint, Prettier) in frontend/eslint.config.js and frontend/.prettierrc
- [x] T008 Create environment configuration templates (backend/.env.example, frontend/.env.example) with all required keys per quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [x] T009 Implement pydantic-settings configuration class (DATABASE_URL, REDIS_URL, JWT_SECRET, JWT_EXPIRE_SECONDS, MAIL_SERVER, MAIL_USERNAME, MAIL_PASSWORD, MAIL_FROM) in backend/src/core/config.py
- [x] T010 Implement async SQLAlchemy engine (asyncpg driver), async session factory, and get_db FastAPI dependency in backend/src/core/database.py
- [x] T011 Implement AuditMixin with created_at, updated_at (TIMESTAMPTZ), created_by, updated_by (UUID FK → user) columns and before-update event listener in backend/src/models/mixins.py
- [x] T012 Configure SQLAlchemy-Continuum (make_versioned() call, transaction metadata plugin for user_id/user_email/ip_address) and declarative Base in backend/src/models/base.py
- [x] T013 Create Organization model (id UUID PK, name, created_at) in backend/src/models/organization.py
- [x] T014 Create Plant model (id UUID PK, organization_id FK, name, code UNIQUE per org, AuditMixin, __versioned__) in backend/src/models/plant.py
- [x] T015 Create User model (id UUID PK, email UNIQUE, hashed_password, full_name, role ENUM administrator/technician/auditor, plant_id FK nullable, is_active, created_at) in backend/src/models/user.py
- [x] T016 Initialize Alembic with async configuration and generate initial migration for Organization, Plant, User tables in backend/migrations/env.py and backend/migrations/versions/0001_initial.py
- [x] T017 Configure fastapi-users with async SQLAlchemy user database, JWT strategy (HS256, configurable expiry), and custom UserManager with role field in backend/src/core/auth.py
- [x] T018 Implement RBAC dependency factory and role guard singletons (require_admin, require_tech, require_any_role) in backend/src/dependencies/auth.py
- [x] T019 Create FastAPI application factory with CORS middleware (configurable origins), global HTTP exception handler, validation error handler, and /api/v1 router prefix in backend/src/main.py
- [x] T020 Mount /api/v1/auth router (POST /login, POST /logout with Redis denylist, GET /me) per contracts/auth-api.md in backend/src/api/auth.py
- [x] T021 Initialize Celery application with Redis broker and result backend, expose celery_app instance in backend/src/tasks/celery_app.py
- [x] T022 Create database seed script (create default organization, plant, and one user per role: admin/tech/auditor with changeme123 passwords) in backend/src/scripts/seed.py
- [x] T023 [P] Configure React Query client (QueryClientProvider, default staleTime 30s, retry 1) and Zustand auth store (token, user, login, logout actions) in frontend/src/main.tsx and frontend/src/store/authStore.ts
- [x] T024 [P] Create typed Axios API client with JWT Bearer Authorization header interceptor, 401 → redirect to login, and base URL from VITE_API_URL in frontend/src/services/api/client.ts
- [x] T025 [P] Create root Layout component (fixed sidebar with navigation links, top header with user/role display, main content outlet) in frontend/src/components/shared/Layout.tsx
- [x] T026 [P] Implement Login page (email/password form, call POST /auth/login, store token in Zustand) and ProtectedRoute wrapper that redirects unauthenticated users in frontend/src/pages/LoginPage.tsx and frontend/src/components/shared/ProtectedRoute.tsx
- [x] T027 [P] Install Capacitor native plugins (@capacitor-community/barcode-scanner, @capawesome-team/capacitor-nfc) and add required Android/iOS permissions in mobile/package.json and mobile/android/app/src/main/AndroidManifest.xml

**Checkpoint**: Foundation complete — auth works, DB connected, frontend renders login, mobile shell runs.

---

## Phase 3: User Story 1 — Registrar y Estructurar Activos de Planta (Priority: P1) 🎯 MVP

**Goal**: Admin can define a full plant asset hierarchy (site → area → equipment → component) with dynamic technical specs, document attachments, and BOM. Techs can locate any asset in ≤30s via tree browse or QR/NFC scan.

**Independent Test**: From a fresh seed environment, configure a plant tree with at least 4 hierarchy levels, attach a PDF manual and a BOM item to an equipment, scan its QR code in the Capacitor mobile app and verify asset summary data appears — all without any work order or maintenance plan data.

### Models

- [x] T028 [P] [US1] Create Area model (id UUID PK, plant_id FK, name, code UNIQUE per plant, AuditMixin, __versioned__) in backend/src/models/area.py
- [x] T029 [P] [US1] Create AssetFamily model (id, organization_id FK, name, category ENUM Rotativo/Estático/Eléctrico/Instrumentación) and DynamicAttributeDefinition model (id, family_id FK, name, data_type ENUM text/number/boolean/date, unit, required) in backend/src/models/asset_family.py
- [x] T030 [P] [US1] Create Asset model (id UUID PK, tag VARCHAR UNIQUE per plant, name, category ENUM, status ENUM Activo/Baja/Inactivo, level ENUM plant/area/equipment/component, plant_id FK, area_id FK nullable, parent_asset_id self-ref FK nullable, family_id FK nullable, install_date, warranty_expiry, AuditMixin, __versioned__, B-tree indexes on plant_id+status and parent_asset_id) in backend/src/models/asset.py
- [x] T031 [P] [US1] Create DynamicAttributeValue model (asset_id FK, definition_id FK, value TEXT, UNIQUE constraint on asset+definition), Document model (asset_id FK, name, file_path, content_type, uploaded_at, uploaded_by FK), Repuesto model (organization_id FK, part_number UNIQUE per org, name, unit, stock_current, stock_min, stock_max, unit_cost, AuditMixin), and BOMItem model (asset_id FK, repuesto_id FK, quantity, unit, UNIQUE on asset+repuesto) in backend/src/models/inventory.py and backend/src/models/document.py
- [x] T032 [US1] Generate Alembic migration for all US1 entities (Area, AssetFamily, DynamicAttributeDefinition, Asset, DynamicAttributeValue, Document, Repuesto, BOMItem) with correct FK ordering in backend/migrations/versions/0002_us1_assets.py

### Services

- [x] T033 [US1] Implement AssetService: create() with tag uniqueness check (HTTP 409 on duplicate per plant), get_tree() recursive query, get_by_id() with dynamic attrs + docs + BOM, update(), deactivate() (rejects if open WOs exist), get_history() via SQLAlchemy-Continuum versions, get_qr_data() in backend/src/services/asset_service.py
- [x] T034 [P] [US1] Implement InventoryService: Repuesto CRUD, BOMItem add/remove, stock_min/max validation (stock_min ≤ stock_max), get_bom_for_asset() in backend/src/services/inventory_service.py

### API

- [x] T035 [US1] Implement assets router with all endpoints per contracts/assets-api.md (GET /plants/{id}/assets with flat/tree/status/level params, POST with RBAC require_admin, GET /{id}, PATCH require_admin, POST /deactivate require_admin, GET /history, GET /qr-data) in backend/src/api/assets.py; mount under /api/v1 in backend/src/main.py
- [x] T036 [P] [US1] Implement asset-families router (GET /asset-families, POST/PATCH/DELETE families and attribute definitions, require_admin for writes) in backend/src/api/asset_families.py; mount under /api/v1
- [x] T037 [P] [US1] Implement documents router (POST /assets/{id}/documents multipart upload with 50 MB size limit, GET /{doc_id}/download serving file from local storage path, require_admin for upload) in backend/src/api/documents.py; mount under /api/v1

### Frontend

- [x] T038 [US1] Build AssetTree component (collapsible tree rendering plant → area → equipment → component hierarchy, expand/collapse nodes, click to select asset, status badge showing Activo/Baja) in frontend/src/components/asset-tree/AssetTree.tsx
- [x] T039 [P] [US1] Build AssetsPage with split layout (AssetTree on left, AssetDetail tabbed panel on right with tabs: Datos Maestros, Atributos Técnicos, Documentos, BOM) in frontend/src/pages/AssetsPage.tsx
- [x] T040 [P] [US1] Build AssetForm modal (create/edit: tag, name, category, level, area selector, parent selector, family selector, install/warranty dates; tag conflict error display) in frontend/src/components/asset-tree/AssetForm.tsx
- [x] T041 [P] [US1] Build BOMPanel component (table of repuesto line items with quantity/unit, add item via Repuesto search combobox, remove item button) in frontend/src/components/asset-tree/BOMPanel.tsx
- [x] T042 [P] [US1] Build DocumentPanel component (list existing documents with download links, file picker for upload, progress indicator, 50 MB size warning) in frontend/src/components/asset-tree/DocumentPanel.tsx
- [x] T043 [P] [US1] Implement React Query hooks for all asset-related API calls (useAssetTree, useAsset, useMutateAsset, useDeactivateAsset, useAssetHistory, useAssetFamilies, useBOM, useDocuments) in frontend/src/hooks/useAssets.ts and frontend/src/hooks/useInventory.ts

### Mobile

- [x] T044 [US1] Implement QR scan page using @capacitor-community/barcode-scanner (trigger scan on button tap, parse scanned asset ID from URL/data, call GET /assets/{id}/qr-data, display tag, name, status, next maintenance date, open WO count) in mobile/src/pages/ScanPage.tsx
- [x] T045 [P] [US1] Implement NFC read handler using @capawesome-team/capacitor-nfc (read NDEF tag on foreground dispatch, extract asset ID from first text record, reuse same qr-data fetch and display flow as ScanPage) in mobile/src/hooks/useNFC.ts

**Checkpoint**: Asset hierarchy fully functional. Admin can configure full plant tree. Tech can browse tree, view asset detail with specs/docs/BOM, and scan QR/NFC on mobile to retrieve asset summary.

---

## Phase 4: User Story 2 — Planificar y Ejecutar Mantenimiento (Priority: P2)

**Goal**: Planner defines time/usage/condition-based PM plans; system auto-generates preventive WOs on trigger. Corrective WOs flow from registration → diagnosis → execution → completed → closed with criticality prioritization.

**Independent Test**: Configure a time-based PM plan (30-day interval) for an existing equipment; manually call POST /maintenance-plans/{id}/generate; verify WO appears in schedule. Then create a corrective WO with impact=5/probability=4, advance it through all states to closed, verify state machine rejects back-transitions.

### Models

- [x] T046 [P] [US2] Create MaintenancePlan model (id UUID PK, asset_id FK, name, trigger_type ENUM time/usage/condition, trigger_interval_days nullable, trigger_interval_hours nullable, condition_description nullable, next_due_date, active BOOLEAN, AuditMixin, __versioned__; CHECK constraint requiring at least one trigger field per type) in backend/src/models/maintenance.py
- [x] T047 [P] [US2] Create WorkOrder model (id UUID PK, number VARCHAR UNIQUE per plant auto-generated OT-YYYY-NNNNN, plant_id FK, asset_id FK, work_order_type ENUM preventive/corrective, status ENUM registered/in_diagnosis/in_execution/completed/closed/cancelled, priority INTEGER computed as impact×probability, impact INTEGER 1-5 nullable, probability INTEGER 1-5 nullable, title, description, diagnosis nullable, result_notes nullable, reported_at TIMESTAMPTZ, started_at nullable, completed_at nullable, closed_at nullable, maintenance_plan_id FK nullable, AuditMixin, __versioned__, indexes on plant_id+status and asset_id+work_order_type) in backend/src/models/work_order.py
- [x] T048 [P] [US2] Create WorkOrderStep model (work_order_id FK, sequence, description, completed BOOLEAN, completed_at nullable, completed_by FK nullable), FailureMode model (work_order_id FK, asset_id FK, description, root_cause nullable, recorded_at, recorded_by FK), LaborEntry model (work_order_id FK, user_id FK, hours DECIMAL, hourly_rate DECIMAL, date DATE), SparePartUsage model (work_order_id FK, repuesto_id FK, quantity DECIMAL, unit_cost_at_use DECIMAL snapshot) in backend/src/models/work_order_detail.py
- [x] T049 [US2] Generate Alembic migration for all US2 entities (MaintenancePlan, WorkOrder, WorkOrderStep, FailureMode, LaborEntry, SparePartUsage) in backend/migrations/versions/0003_us2_maintenance.py

### Services

- [x] T050 [US2] Implement MaintenanceService: create/update/deactivate plan, evaluate_triggers() scanning active plans where next_due_date ≤ today, generate_work_order() creating preventive WO from plan, compute_next_due_date() advancing next_due_date by interval, get_schedule() returning date-range view for Gantt in backend/src/services/maintenance_service.py
- [x] T051 [US2] Implement WorkOrderService: create_corrective() with auto-number generation and Baja/Inactivo asset check (HTTP 422), transition() enforcing allowed state machine transitions only (HTTP 422 on invalid), add_labor_entry(), consume_spare_part() with stock decrement and HTTP 422 on insufficient stock, add_failure_mode(), add_step(), get_detail() aggregating all sub-entities in backend/src/services/work_order_service.py
- [x] T052 [US2] Implement Celery periodic task (runs daily at 06:00 via Celery beat) that calls MaintenanceService.evaluate_triggers() and generates preventive WOs for all plants in backend/src/tasks/maintenance_tasks.py; register schedule in backend/src/tasks/celery_app.py

### API

- [x] T053 [US2] Implement maintenance-plans router per contracts/maintenance-plans-api.md (GET /assets/{id}/maintenance-plans, POST require_admin, PATCH require_admin, GET /plants/{id}/maintenance-schedule with date_from/date_to, POST /{id}/generate require_admin) in backend/src/api/maintenance_plans.py; mount under /api/v1
- [x] T054 [US2] Implement work-orders router per contracts/work-orders-api.md (GET list with status/type/asset/priority/date filters and pagination, POST corrective require_tech, GET detail, PATCH /transition require_tech with state machine enforcement, PATCH edit require_tech, POST /labor require_tech, POST /spare-parts require_tech, POST /failure-modes require_tech) in backend/src/api/work_orders.py; mount under /api/v1

### Frontend

- [x] T055 [US2] Build WorkOrderBoard component (kanban columns for registered, in_diagnosis, in_execution, completed; card shows WO number, asset tag, priority badge, reported_at; drag-or-button state transition) in frontend/src/components/work-order/WorkOrderBoard.tsx
- [x] T056 [P] [US2] Build WorkOrdersPage with board view and WorkOrderDetail side panel (steps checklist with complete buttons, diagnosis/result notes text areas, failure mode list with add form, labor entry table with add form, spare parts consumed table with add form) in frontend/src/pages/WorkOrdersPage.tsx
- [x] T057 [P] [US2] Build WorkOrderForm modal (create corrective WO: asset search, title, description, impact 1-5 slider, probability 1-5 slider, computed priority display) in frontend/src/components/work-order/WorkOrderForm.tsx
- [x] T058 [P] [US2] Build MaintenancePlanForm component (trigger type radio: time/usage/condition; conditional interval or condition fields; asset association display) in frontend/src/components/maintenance/MaintenancePlanForm.tsx
- [x] T059 [US2] Build MaintenancePage with MaintenancePlanForm panel and full-year Gantt using gantt-task-react (ViewMode.Month default, task bars per maintenance event, click bar to open linked WO detail) in frontend/src/pages/MaintenancePage.tsx and frontend/src/components/maintenance/MaintenanceGantt.tsx
- [x] T060 [P] [US2] Implement React Query hooks for work orders and maintenance plans (useWorkOrders, useWorkOrder, useTransitionWO, useCreateWO, useMaintenancePlans, useMaintenanceSchedule, useMutateMaintenancePlan) in frontend/src/hooks/useWorkOrders.ts and frontend/src/hooks/useMaintenancePlans.ts

**Checkpoint**: Full maintenance cycle operational. Preventive WOs auto-generated by Celery. Corrective WOs managed end-to-end through lifecycle with criticality prioritization.

---

## Phase 5: User Story 3 — Consultar Historial, KPIs y Costos (Priority: P3)

**Goal**: Reliability manager and auditors can view MTBF/MTTR per asset, plant availability dashboard, and cost reports (labor + spare parts) by asset and date range, with email alerts for warranty expiry, overdue maintenance, and low stock.

**Independent Test**: Without creating new WOs or plans, query an asset with ≥3 completed corrective WOs, verify MTBF/MTTR display (and suppression for assets with <3 failures), generate a cost report for a 12-month window and confirm total equals sum of LaborEntry.hours×hourly_rate + SparePartUsage.quantity×unit_cost_at_use for that asset and period.

### Models

- [x] T061 [US3] Create AlertEvent model (id UUID PK, alert_type ENUM warranty_expiry/maintenance_due/stock_low, entity_type ENUM asset/repuesto/maintenance_plan, entity_id UUID, plant_id FK, message TEXT, triggered_at TIMESTAMPTZ, acknowledged_at nullable, acknowledged_by FK nullable, email_sent BOOLEAN default false, email_sent_at nullable) in backend/src/models/alert.py
- [x] T062 [US3] Generate Alembic migration for US3 entities (AlertEvent) in backend/migrations/versions/0004_us3_kpi_alerts.py

### Services

- [x] T063 [US3] Implement KPIService: compute_reliability() running the LAG() window function SQL query (filter corrective WOs by plant and date range, compute mtbf_hours and mttr_hours per asset, compute availability = mtbf/(mtbf+mttr), suppress assets with failure_count < 3), get_dashboard_summary() aggregating WO counts by status and upcoming maintenance in 30d in backend/src/services/kpi_service.py
- [x] T064 [P] [US3] Implement ReportService: generate_cost_report() querying LaborEntry (hours×hourly_rate) and SparePartUsage (quantity×unit_cost_at_use) joined to WorkOrders in date range, group by asset, return per-asset labor_cost, spare_parts_cost, total_cost, work_order_count; format_csv() serializing result to RFC 4180 CSV in backend/src/services/report_service.py
- [x] T065 [P] [US3] Implement AlertService: detect_warranty_expiry() scanning Asset.warranty_expiry ≤ today+30d, detect_maintenance_due() scanning MaintenancePlans where next_due_date < today and no open WO exists, detect_stock_low() scanning Repuesto where stock_current ≤ stock_min; for each detection create AlertEvent record and enqueue email Celery task if email_sent=false in backend/src/services/alert_service.py
- [x] T066 [US3] Implement Celery beat daily alert detection task (06:30 daily, after maintenance task) calling AlertService detect methods for all active plants in backend/src/tasks/alert_tasks.py; register in Celery beat schedule in backend/src/tasks/celery_app.py
- [x] T067 [P] [US3] Implement email dispatch: configure fastapi-mail ConnectionConfig from settings, create send_alert_email() Celery task (renders plain-text message with alert type, entity name, plant, triggered_at; calls fastapi-mail send_message; updates AlertEvent.email_sent and email_sent_at) in backend/src/tasks/email_tasks.py

### API

- [x] T068 [US3] Implement kpi router per contracts/kpi-api.md (GET /plants/{id}/kpi/reliability with date_from/date_to/asset_id params returning per-asset MTBF/MTTR/availability, GET /plants/{id}/dashboard with period param, GET /plants/{id}/reports/costs with date range and format=json|csv returning appropriate Content-Type, GET /plants/{id}/alerts with acknowledged/type filters, POST /alerts/{id}/acknowledge require_tech) in backend/src/api/kpi.py; mount under /api/v1

### Frontend

- [x] T069 [US3] Build DashboardPage with summary tiles (open WOs by status, average plant availability %, upcoming maintenance count 30d, open alerts count) and quick links to work order board and alert list in frontend/src/pages/DashboardPage.tsx
- [x] T070 [P] [US3] Build ReliabilityChart component (grouped bar chart showing MTBF and MTTR in hours per asset for selected date range; suppress assets with insufficient data with tooltip explanation) in frontend/src/components/kpi/ReliabilityChart.tsx
- [x] T071 [P] [US3] Build ReportsPage with date range picker (date_from/date_to), per-asset cost table (columns: asset tag, name, labor cost, spare parts cost, total cost, WO count), grand total row, and CSV download button triggering GET /reports/costs?format=csv in frontend/src/pages/ReportsPage.tsx
- [x] T072 [P] [US3] Build AlertList component (paginated list of AlertEvent with type icon, entity name, plant, triggered_at, status badge Acknowledged/Pending, Acknowledge button visible to admin/tech) in frontend/src/components/shared/AlertList.tsx and embed in DashboardPage sidebar
- [x] T073 [P] [US3] Implement React Query hooks for KPI and reporting (useReliability, useDashboard, useCostReport, useAlerts, useAcknowledgeAlert) in frontend/src/hooks/useKPI.ts and frontend/src/hooks/useAlerts.ts

**Checkpoint**: All three user stories operational. System provides asset registry, full maintenance lifecycle, reliability KPIs, cost reports, and email alerting.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Security hardening, multi-plant segregation validation, mobile resilience, and end-to-end acceptance.

- [x] T074 Audit all service methods and API list endpoints to enforce plant_id filtering from JWT claims — no query may return data across plant boundaries unless user.plant_id is null (org-level admin) in backend/src/services/ and backend/src/api/
- [x] T075 [P] Add network connectivity detection to Capacitor mobile app (check Network.getStatus() on app resume, show NetworkError screen with Retry button if offline, hide scanner controls when offline) in mobile/src/components/NetworkError.tsx and mobile/src/App.tsx
- [x] T076 [P] Verify stock_low alert integration in AlertService.detect_stock_low() covers Repuesto records across all plants in org; add plant_id to AlertEvent for stock alerts; add GET /plants/{id}/alerts?type=stock_low to the existing kpi router in backend/src/services/alert_service.py
- [x] T077 [P] Add security headers middleware (X-Content-Type-Options, X-Frame-Options, Strict-Transport-Security, Content-Security-Policy) and verify JWT Redis denylist is checked on every protected route in backend/src/main.py
- [x] T078 [P] Add asset location change tracking: verify SQLAlchemy-Continuum captures area_id and plant_id changes on Asset; confirm GET /assets/{id}/history response includes these field changes with user attribution in backend/src/api/assets.py
- [ ] T079 Run full quickstart.md validation — follow the guide from scratch in a clean Docker environment, seed data, register a 4-level asset tree, define a PM plan, trigger a WO, record labor and spare parts, verify MTBF display and cost report output match source data

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Requires Phase 1 complete — **BLOCKS all user stories**
- **US1 (Phase 3)**: Requires Phase 2 complete — no dependency on US2 or US3
- **US2 (Phase 4)**: Requires Phase 2 complete + Asset model (T030) — no dependency on US3
- **US3 (Phase 5)**: Requires Phase 2 complete + WorkOrder model (T047) for KPI queries
- **Polish (Phase 6)**: Requires all desired user stories complete

### User Story Dependencies

- **US1 (P1)**: Independent after Foundational — delivers standalone asset registry and QR/NFC mobile
- **US2 (P2)**: References Asset (plant_id, asset_id on WorkOrder) — can start after T030 is done; **independently testable** without US3
- **US3 (P3)**: References WorkOrder data for MTBF/MTTR — can start after T047 is done; **independently testable** without US1 mobile features

### Within Each User Story

- Models (T028-T031, T046-T048, T061) → Migration → Services → API → Frontend
- [P] tasks within a phase can be worked simultaneously on different files
- All models within a phase marked [P] can be implemented in parallel

### Parallel Opportunities

- All Phase 1 [P] tasks (T003-T007): run simultaneously after T001-T002
- All Phase 2 [P] tasks (T023-T027): run simultaneously after T019
- US1 models (T028-T031): all [P], run after Foundational complete
- US1 services (T033, T034): T034 parallel to T033
- US1 API (T035-T037): T036, T037 parallel after T035
- US1 frontend (T038-T043): T039-T043 all [P] after T038
- US1 mobile (T044-T045): T045 parallel to T044
- US2 models (T046-T048): all [P], run simultaneously
- US2 services: T050 and T051 [P] in parallel
- US2 frontend: T056-T058 all [P] after T055
- US3 services: T063-T067 — T064-T067 all [P] in parallel with T063
- US3 frontend: T070-T073 all [P] after T069

---

## Parallel Example: User Story 1

```bash
# After Foundational complete, launch all US1 models simultaneously:
Task: "T028 Area model in backend/src/models/area.py"
Task: "T029 AssetFamily models in backend/src/models/asset_family.py"
Task: "T030 Asset model in backend/src/models/asset.py"
Task: "T031 Inventory/Document models in backend/src/models/inventory.py"

# After T032 migration — launch services in parallel:
Task: "T033 AssetService in backend/src/services/asset_service.py"
Task: "T034 InventoryService in backend/src/services/inventory_service.py"

# After T033/T034 — launch frontend components in parallel:
Task: "T039 AssetsPage in frontend/src/pages/AssetsPage.tsx"
Task: "T040 AssetForm in frontend/src/components/asset-tree/AssetForm.tsx"
Task: "T041 BOMPanel in frontend/src/components/asset-tree/BOMPanel.tsx"
Task: "T042 DocumentPanel in frontend/src/components/asset-tree/DocumentPanel.tsx"
Task: "T043 React Query hooks in frontend/src/hooks/useAssets.ts"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T008)
2. Complete Phase 2: Foundational (T009–T027) — **critical blocker**
3. Complete Phase 3: User Story 1 (T028–T045)
4. **STOP and VALIDATE**: Test independent test scenario for US1
5. Deploy / demo asset registry with QR mobile scanning

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. US1 → Asset registry MVP — test independently → deploy
3. US2 → Maintenance lifecycle — test independently → deploy
4. US3 → KPIs + reporting + alerts — test independently → deploy
5. Polish → Harden and validate

### Parallel Team Strategy

With 3+ developers after Foundational:
- **Dev A**: US1 — asset registry and mobile QR (T028–T045)
- **Dev B**: US2 — maintenance plans and work orders (T046–T060)
- **Dev C**: US3 — KPIs, reports, alerts (T061–T073)

Stories complete independently; integrate at Polish phase.

---

## Notes

- [P] tasks operate on different files with no incomplete-task dependencies — safe to parallelize
- [US1/US2/US3] label maps every task to its user story for traceability
- Each user story has an explicit independent test that can be verified without running other stories
- Verify Foundation checkpoint before starting any user story work
- Commit after each task or logical group (migration + corresponding model)
- Stop at each user story checkpoint to validate story independently before continuing
- T074 (multi-plant segregation) is critical for ISO 55000 compliance — do not skip in Polish phase
