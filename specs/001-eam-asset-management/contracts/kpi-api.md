# Contract: KPI & Reports API

**Base path**: `/api/v1`
**Auth**: JWT Bearer required. All endpoints: administrator, technician, auditor.

---

## GET /plants/{plant_id}/kpi/reliability

Return MTBF, MTTR, and availability per asset for a date range.

**Query params**:
- `date_from`, `date_to` (required)
- `asset_id` (optional — single asset)

**Response 200**:
```json
{
  "date_from": "2025-01-01",
  "date_to": "2025-12-31",
  "assets": [
    {
      "asset_id": "uuid",
      "asset_tag": "string",
      "asset_name": "string",
      "failure_count": 5,
      "mtbf_hours": 720.4,
      "mttr_hours": 8.2,
      "availability": 0.9887
    }
  ]
}
```

**Note**: Assets with `failure_count < 3` are omitted (statistically insufficient).

---

## GET /plants/{plant_id}/dashboard

Return aggregated dashboard data (work order backlog + availability summary).

**Query params**:
- `period=week|month|quarter` (default: month)

**Response 200**:
```json
{
  "period": "month",
  "work_orders": {
    "registered": 12,
    "in_diagnosis": 5,
    "in_execution": 8,
    "completed_this_period": 34,
    "overdue": 3
  },
  "availability_avg": 0.9721,
  "upcoming_maintenance_30d": 7,
  "open_alerts": 4
}
```

---

## GET /plants/{plant_id}/reports/costs

Return cost report by asset for a date range.

**Query params**:
- `date_from`, `date_to` (required)
- `asset_id` (optional)
- `format=json|csv` (default: json)

**Response 200 (json)**:
```json
{
  "date_from": "2025-01-01",
  "date_to": "2025-12-31",
  "total_cost": 185000.00,
  "assets": [
    {
      "asset_id": "uuid",
      "asset_tag": "string",
      "asset_name": "string",
      "labor_cost": 45000.00,
      "spare_parts_cost": 32000.00,
      "total_cost": 77000.00,
      "work_order_count": 8
    }
  ]
}
```

**Response 200 (csv)**: `Content-Type: text/csv` with same columns.

---

## GET /plants/{plant_id}/alerts

List active alert events.

**Query params**:
- `acknowledged=true|false` (default: false — unacknowledged only)
- `type=warranty_expiry|maintenance_due|stock_low`

**Response 200**: Array of AlertEvent objects.

---

## POST /alerts/{alert_id}/acknowledge

Mark alert as acknowledged.

**Response 200**: Updated AlertEvent.
**Roles**: administrator, technician
