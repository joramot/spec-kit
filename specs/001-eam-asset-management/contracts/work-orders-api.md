# Contract: Work Orders API

**Base path**: `/api/v1`
**Auth**: JWT Bearer required. Role gates noted per endpoint.

---

## GET /plants/{plant_id}/work-orders

List work orders with filtering.

**Query params**:
- `status=registered|in_diagnosis|in_execution|completed|closed|cancelled`
- `type=preventive|corrective`
- `asset_id=uuid`
- `priority_min=1` — filter by minimum priority (1–25)
- `date_from`, `date_to` — filter by `reported_at`
- `page`, `page_size` (default 50)

**Response 200**:
```json
{
  "items": [
    {
      "id": "uuid",
      "number": "OT-2026-00042",
      "asset": { "id": "uuid", "tag": "string", "name": "string" },
      "work_order_type": "corrective",
      "status": "in_execution",
      "priority": 20,
      "title": "string",
      "reported_at": "2026-03-09T08:00:00Z",
      "reported_by": "uuid"
    }
  ],
  "total": 142,
  "page": 1,
  "page_size": 50
}
```

**Roles**: administrator, technician, auditor

---

## POST /plants/{plant_id}/work-orders

Create a new corrective work order.

**Request**:
```json
{
  "asset_id": "uuid",
  "title": "string",
  "description": "string",
  "reported_at": "2026-03-09T08:00:00Z",
  "impact": 4,
  "probability": 3
}
```

**Response 201**: Created work order.
**Response 422**: Asset is `Baja/Inactivo` — cannot create work order.

**Roles**: administrator, technician

---

## GET /work-orders/{work_order_id}

Return full work order detail.

**Response 200**:
```json
{
  "id": "uuid",
  "number": "OT-2026-00042",
  "asset": { "id": "uuid", "tag": "string", "name": "string" },
  "work_order_type": "corrective",
  "status": "in_execution",
  "priority": 20,
  "impact": 4,
  "probability": 3,
  "title": "string",
  "description": "string",
  "diagnosis": "string | null",
  "result_notes": "string | null",
  "reported_at": "2026-03-09T08:00:00Z",
  "started_at": "2026-03-09T09:00:00Z",
  "completed_at": null,
  "closed_at": null,
  "maintenance_plan_id": null,
  "steps": [
    { "sequence": 1, "description": "string", "completed": false }
  ],
  "failure_modes": [
    { "description": "string", "root_cause": "string | null" }
  ],
  "labor_entries": [
    { "user_id": "uuid", "hours": 2.5, "date": "2026-03-09" }
  ],
  "spare_part_usages": [
    { "repuesto_id": "uuid", "quantity": 1, "unit_cost_at_use": 250.00 }
  ]
}
```

**Roles**: administrator, technician, auditor

---

## PATCH /work-orders/{work_order_id}/transition

Advance work order to the next state.

**Request**:
```json
{
  "target_status": "in_diagnosis | in_execution | completed | closed | cancelled",
  "notes": "string | null"
}
```

**Response 200**: Updated work order.
**Response 422**: Invalid transition (e.g., jumping states, back-transition).

**Allowed transitions**:
- `registered` → `in_diagnosis`, `cancelled`
- `in_diagnosis` → `in_execution`, `cancelled`
- `in_execution` → `completed`
- `completed` → `closed`

**Roles**: administrator, technician (administrator only for `closed`)

---

## PATCH /work-orders/{work_order_id}

Update editable fields (title, description, diagnosis, result_notes, impact, probability).
Only allowed while `status` is not `closed` or `cancelled`.

**Roles**: administrator, technician

---

## POST /work-orders/{work_order_id}/labor

Add a labor entry.

**Request**:
```json
{ "hours": 2.5, "date": "2026-03-09" }
```

**Response 201**: Labor entry.
**Roles**: administrator, technician

---

## POST /work-orders/{work_order_id}/spare-parts

Record spare part consumption.

**Request**:
```json
{ "repuesto_id": "uuid", "quantity": 2 }
```

**Response 201**: Usage entry (unit cost snapshot taken from current Repuesto.unit_cost).
**Response 422**: Insufficient stock.

**Roles**: administrator, technician

---

## POST /work-orders/{work_order_id}/failure-modes

Add a failure mode record.

**Request**:
```json
{ "description": "string", "root_cause": "string | null" }
```

**Response 201**: FailureMode object.
**Roles**: administrator, technician
