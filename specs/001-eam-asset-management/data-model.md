# Data Model: EAM Asset Management

**Feature**: `001-eam-asset-management` | **Date**: 2026-03-09

---

## Entity Overview

```
Organization
└── Plant (Sitio/Planta)
    └── Area (Área/Línea)
        └── Asset (Equipo Padre)
            └── Asset (Sub-equipo/Componente)

AssetFamily ──► DynamicAttributeDefinition
Asset ──────────► DynamicAttributeValue
Asset ──────────► Document
Asset ──────────► BOMItem ──► Repuesto
Asset ──────────► MaintenancePlan ──► WorkOrder
WorkOrder ──────► WorkOrderStep
WorkOrder ──────► FailureMode
WorkOrder ──────► LaborEntry
WorkOrder ──────► SparePartUsage ──► Repuesto
User ───────────► Role
AlertEvent ─────► User (recipient)
```

---

## Entities

### Organization

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| name | VARCHAR(200) | NOT NULL |
| created_at | TIMESTAMPTZ | NOT NULL, default now() |

### Plant (Sitio/Planta)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| organization_id | UUID | FK → Organization, NOT NULL |
| name | VARCHAR(200) | NOT NULL |
| code | VARCHAR(50) | NOT NULL, UNIQUE per org |
| created_at | TIMESTAMPTZ | NOT NULL |
| created_by | UUID | FK → User |
| updated_at | TIMESTAMPTZ | NOT NULL |
| updated_by | UUID | FK → User |

**Versioned**: yes (`__versioned__ = {}` via SQLAlchemy-Continuum)

---

### Area (Área/Línea)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| plant_id | UUID | FK → Plant, NOT NULL |
| name | VARCHAR(200) | NOT NULL |
| code | VARCHAR(50) | NOT NULL, UNIQUE per plant |
| created_at / updated_at / by | TIMESTAMPTZ / UUID | AuditMixin |

**Versioned**: yes

---

### AssetFamily (Familia de Activo)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| name | VARCHAR(100) | NOT NULL, UNIQUE per org |
| category | ENUM | Rotativo \| Estático \| Eléctrico \| Instrumentación |
| organization_id | UUID | FK → Organization |

### DynamicAttributeDefinition

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| family_id | UUID | FK → AssetFamily |
| name | VARCHAR(100) | NOT NULL |
| data_type | ENUM | text \| number \| boolean \| date |
| unit | VARCHAR(30) | nullable |
| required | BOOLEAN | default false |

---

### Asset (Activo — all hierarchy levels)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| tag | VARCHAR(100) | NOT NULL, UNIQUE per plant |
| name | VARCHAR(200) | NOT NULL |
| category | ENUM | Rotativo \| Estático \| Eléctrico \| Instrumentación |
| status | ENUM | Activo \| Baja/Inactivo | NOT NULL, default Activo |
| level | ENUM | plant \| area \| equipment \| component | NOT NULL |
| plant_id | UUID | FK → Plant, NOT NULL |
| area_id | UUID | FK → Area, nullable (null for plant-level nodes) |
| parent_asset_id | UUID | FK → Asset (self-referential), nullable |
| family_id | UUID | FK → AssetFamily, nullable |
| install_date | DATE | nullable |
| warranty_expiry | DATE | nullable |
| created_at / updated_at / by | TIMESTAMPTZ / UUID | AuditMixin |

**Uniqueness**: (`tag`, `plant_id`) — duplicate tags within a plant are rejected with HTTP 409.

**Soft-delete rule**: Assets with any associated WorkOrder MUST NOT be hard-deleted. Setting `status = Baja/Inactivo` is the only allowed deactivation path.

**Versioned**: yes

**Indexes**:
- B-tree on `plant_id, status`
- B-tree on `parent_asset_id`
- BRIN on `created_at` (audit tables)

### DynamicAttributeValue

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| asset_id | UUID | FK → Asset |
| definition_id | UUID | FK → DynamicAttributeDefinition |
| value | TEXT | NOT NULL (cast to appropriate type at read time) |

**Unique**: (`asset_id`, `definition_id`)

### Document

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| asset_id | UUID | FK → Asset |
| name | VARCHAR(200) | NOT NULL |
| file_path | TEXT | NOT NULL (object storage key) |
| content_type | VARCHAR(100) | NOT NULL |
| uploaded_at | TIMESTAMPTZ | NOT NULL |
| uploaded_by | UUID | FK → User |

---

### Repuesto (Spare Part)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| organization_id | UUID | FK → Organization |
| part_number | VARCHAR(100) | NOT NULL, UNIQUE per org |
| name | VARCHAR(200) | NOT NULL |
| unit | VARCHAR(30) | NOT NULL |
| stock_current | DECIMAL(10,2) | NOT NULL, default 0 |
| stock_min | DECIMAL(10,2) | NOT NULL |
| stock_max | DECIMAL(10,2) | NOT NULL |
| unit_cost | DECIMAL(12,2) | NOT NULL |
| created_at / updated_at / by | TIMESTAMPTZ / UUID | AuditMixin |

**Constraint**: `stock_min ≤ stock_max`

**Alert trigger**: alert generated when `stock_current ≤ stock_min`

### BOMItem

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| asset_id | UUID | FK → Asset |
| repuesto_id | UUID | FK → Repuesto |
| quantity | DECIMAL(10,2) | NOT NULL, > 0 |
| unit | VARCHAR(30) | NOT NULL |

**Unique**: (`asset_id`, `repuesto_id`)

---

### MaintenancePlan (Plan de Mantenimiento)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| asset_id | UUID | FK → Asset, NOT NULL |
| name | VARCHAR(200) | NOT NULL |
| trigger_type | ENUM | time \| usage \| condition | NOT NULL |
| trigger_interval_days | INTEGER | nullable (required if trigger_type=time) |
| trigger_interval_hours | DECIMAL(10,2) | nullable (required if trigger_type=usage) |
| condition_description | TEXT | nullable (required if trigger_type=condition) |
| next_due_date | DATE | computed/managed by scheduler |
| active | BOOLEAN | NOT NULL, default true |
| created_at / updated_at / by | TIMESTAMPTZ / UUID | AuditMixin |

**Versioned**: yes

---

### WorkOrder (Orden de Trabajo)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| number | VARCHAR(50) | NOT NULL, UNIQUE per plant (auto-generated) |
| plant_id | UUID | FK → Plant, NOT NULL |
| asset_id | UUID | FK → Asset, NOT NULL |
| work_order_type | ENUM | preventive \| corrective | NOT NULL |
| status | ENUM | see state machine below | NOT NULL |
| priority | INTEGER | 1–5 (from criticality matrix), nullable |
| impact | INTEGER | 1–5 (Impacto axis), nullable |
| probability | INTEGER | 1–5 (Probabilidad axis), nullable |
| title | VARCHAR(300) | NOT NULL |
| description | TEXT | NOT NULL |
| reported_at | TIMESTAMPTZ | NOT NULL (failure timestamp for corrective WO) |
| reported_by | UUID | FK → User |
| started_at | TIMESTAMPTZ | nullable |
| completed_at | TIMESTAMPTZ | nullable (equipment back in service) |
| closed_at | TIMESTAMPTZ | nullable (administrative closure) |
| diagnosis | TEXT | nullable |
| result_notes | TEXT | nullable |
| maintenance_plan_id | UUID | FK → MaintenancePlan, nullable (preventive only) |
| created_at / updated_at / by | TIMESTAMPTZ / UUID | AuditMixin |

**Computed**: `priority = impact × probability` (set on save when both present)

**Constraint**: WorkOrder on a `Baja/Inactivo` asset is rejected with HTTP 422.

**Versioned**: yes

**Indexes**: B-tree on `(plant_id, status)`, `(asset_id, work_order_type)`, `(reported_at)`

#### WorkOrder State Machine

```
[NEW] ──► registered ──► in_diagnosis ──► in_execution ──► completed ──► closed
                                                                  │
                                                               (rejected)
                                                                  │
                                                               cancelled
```

| State | Description |
|---|---|
| `registered` | Initial state; WO created, not yet assigned |
| `in_diagnosis` | Technician performing root cause analysis |
| `in_execution` | Repair/maintenance in progress |
| `completed` | Equipment back in service; `completed_at` set |
| `closed` | Administrative closure; `closed_at` set |
| `cancelled` | WO voided before completion |

**Allowed transitions**:
- `registered` → `in_diagnosis`, `cancelled`
- `in_diagnosis` → `in_execution`, `cancelled`
- `in_execution` → `completed`, `cancelled`
- `completed` → `closed`
- No back-transitions allowed

### WorkOrderStep

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| work_order_id | UUID | FK → WorkOrder |
| sequence | INTEGER | NOT NULL |
| description | TEXT | NOT NULL |
| completed | BOOLEAN | NOT NULL, default false |
| completed_at | TIMESTAMPTZ | nullable |
| completed_by | UUID | FK → User, nullable |

### FailureMode (Modo de Falla)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| work_order_id | UUID | FK → WorkOrder |
| asset_id | UUID | FK → Asset |
| description | TEXT | NOT NULL |
| root_cause | TEXT | nullable |
| recorded_at | TIMESTAMPTZ | NOT NULL |
| recorded_by | UUID | FK → User |

### LaborEntry (Horas de Mano de Obra)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| work_order_id | UUID | FK → WorkOrder |
| user_id | UUID | FK → User |
| hours | DECIMAL(6,2) | NOT NULL, > 0 |
| hourly_rate | DECIMAL(10,2) | NOT NULL |
| date | DATE | NOT NULL |

### SparePartUsage (Repuestos Consumidos)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| work_order_id | UUID | FK → WorkOrder |
| repuesto_id | UUID | FK → Repuesto |
| quantity | DECIMAL(10,2) | NOT NULL, > 0 |
| unit_cost_at_use | DECIMAL(12,2) | NOT NULL (snapshot at time of use) |

---

### User

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| email | VARCHAR(254) | NOT NULL, UNIQUE |
| hashed_password | TEXT | NOT NULL |
| full_name | VARCHAR(200) | NOT NULL |
| role | ENUM | administrator \| technician \| auditor | NOT NULL |
| plant_id | UUID | FK → Plant, nullable (null = access all plants in org) |
| is_active | BOOLEAN | NOT NULL, default true |
| created_at | TIMESTAMPTZ | NOT NULL |

---

### AlertEvent (Evento de Alerta)

| Field | Type | Constraints |
|---|---|---|
| id | UUID | PK |
| alert_type | ENUM | warranty_expiry \| maintenance_due \| stock_low | NOT NULL |
| entity_type | ENUM | asset \| repuesto \| maintenance_plan | NOT NULL |
| entity_id | UUID | NOT NULL |
| plant_id | UUID | FK → Plant |
| message | TEXT | NOT NULL |
| triggered_at | TIMESTAMPTZ | NOT NULL |
| acknowledged_at | TIMESTAMPTZ | nullable |
| acknowledged_by | UUID | FK → User, nullable |
| email_sent | BOOLEAN | NOT NULL, default false |
| email_sent_at | TIMESTAMPTZ | nullable |

---

## KPI Computation

### MTBF / MTTR

Computed by `kpi_service.py` using PostgreSQL window functions:

```sql
WITH failure_orders AS (
    SELECT asset_id,
           reported_at    AS failure_start,
           completed_at   AS repair_end,
           EXTRACT(EPOCH FROM (completed_at - reported_at)) / 3600.0 AS repair_hours
    FROM work_orders
    WHERE work_order_type = 'corrective'
      AND status IN ('completed', 'closed')
      AND completed_at IS NOT NULL
      AND plant_id = :plant_id
      AND reported_at BETWEEN :date_from AND :date_to
),
with_gaps AS (
    SELECT asset_id, failure_start, repair_end, repair_hours,
           EXTRACT(EPOCH FROM (
               failure_start - LAG(repair_end) OVER (PARTITION BY asset_id ORDER BY failure_start)
           )) / 3600.0 AS uptime_hours
    FROM failure_orders
)
SELECT asset_id,
       COUNT(*)                    AS failure_count,
       AVG(uptime_hours)           AS mtbf_hours,
       AVG(repair_hours)           AS mttr_hours,
       AVG(uptime_hours) /
       NULLIF(AVG(uptime_hours) + AVG(repair_hours), 0) AS availability
FROM with_gaps
WHERE uptime_hours IS NOT NULL
GROUP BY asset_id
HAVING COUNT(*) >= 3;
```

---

## Audit Trail Strategy

All versioned entities produce `*_version` shadow tables via `SQLAlchemy-Continuum`. Every write operation attaches `user_id`, `user_email`, and `ip_address` to the transaction metadata via a FastAPI dependency. `AuditMixin` columns (`created_at`, `updated_at`, `created_by`, `updated_by`) on primary tables allow fast last-editor lookup without joins.
