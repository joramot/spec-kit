# Contract: Maintenance Plans API

**Base path**: `/api/v1`
**Auth**: JWT Bearer required.

---

## GET /assets/{asset_id}/maintenance-plans

List maintenance plans for an asset.

**Response 200**:
```json
[
  {
    "id": "uuid",
    "name": "Inspección anual rodamientos",
    "trigger_type": "time | usage | condition",
    "trigger_interval_days": 365,
    "trigger_interval_hours": null,
    "condition_description": null,
    "next_due_date": "2026-06-01",
    "active": true
  }
]
```

**Roles**: administrator, technician, auditor

---

## POST /assets/{asset_id}/maintenance-plans

Create a maintenance plan.

**Request**:
```json
{
  "name": "string",
  "trigger_type": "time | usage | condition",
  "trigger_interval_days": 365,
  "trigger_interval_hours": null,
  "condition_description": null
}
```

**Validation**:
- If `trigger_type = time`: `trigger_interval_days` is required, > 0.
- If `trigger_type = usage`: `trigger_interval_hours` is required, > 0.
- If `trigger_type = condition`: `condition_description` is required.

**Response 201**: Created plan.
**Response 422**: Asset is `Baja/Inactivo` or validation failure.

**Roles**: administrator

---

## PATCH /maintenance-plans/{plan_id}

Update plan fields or toggle `active`.

**Response 200**: Updated plan.
**Roles**: administrator

---

## GET /plants/{plant_id}/maintenance-schedule

Return scheduled maintenance for Gantt/calendar view.

**Query params**:
- `date_from`, `date_to` (required, max 1-year window)
- `asset_id` (optional filter)

**Response 200**:
```json
[
  {
    "id": "uuid",
    "plan_id": "uuid",
    "asset_id": "uuid",
    "asset_name": "string",
    "asset_tag": "string",
    "title": "string",
    "due_date": "2026-06-01",
    "status": "planned | generated | completed",
    "work_order_id": "uuid | null"
  }
]
```

**Roles**: administrator, technician, auditor

---

## POST /maintenance-plans/{plan_id}/generate

Manually trigger work order generation for a maintenance plan (for testing or override).

**Response 201**: Generated WorkOrder.
**Roles**: administrator
