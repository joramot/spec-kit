# Contract: Assets API

**Base path**: `/api/v1`
**Auth**: JWT Bearer required. Role gates noted per endpoint.

---

## GET /plants/{plant_id}/assets

Return asset tree for a plant (hierarchical or flat list).

**Query params**:
- `flat=true` — return flat list with `parent_asset_id` instead of nested tree
- `status=activo|baja` — filter by status (default: `activo`)
- `level=plant|area|equipment|component` — filter by hierarchy level

**Response 200**:
```json
[
  {
    "id": "uuid",
    "tag": "PLT-001-MOT-01",
    "name": "Motor Principal Línea 1",
    "category": "Rotativo",
    "status": "Activo",
    "level": "equipment",
    "plant_id": "uuid",
    "area_id": "uuid",
    "parent_asset_id": "uuid | null",
    "family_id": "uuid | null",
    "install_date": "2022-01-15",
    "warranty_expiry": "2025-01-15",
    "children": []
  }
]
```

**Roles**: administrator, technician, auditor

---

## POST /plants/{plant_id}/assets

Create a new asset.

**Request**:
```json
{
  "tag": "string",
  "name": "string",
  "category": "Rotativo | Estático | Eléctrico | Instrumentación",
  "level": "area | equipment | component",
  "area_id": "uuid | null",
  "parent_asset_id": "uuid | null",
  "family_id": "uuid | null",
  "install_date": "2024-01-01",
  "warranty_expiry": "2027-01-01"
}
```

**Response 201**: Created asset object.
**Response 409**: Tag already exists in this plant.
**Response 422**: Validation error (e.g., `area_id` required for equipment level).

**Roles**: administrator

---

## GET /assets/{asset_id}

Return full asset detail including dynamic attributes and documents.

**Response 200**:
```json
{
  "id": "uuid",
  "tag": "string",
  "name": "string",
  "category": "string",
  "status": "Activo | Baja/Inactivo",
  "level": "string",
  "family": { "id": "uuid", "name": "string" },
  "dynamic_attributes": [
    { "name": "Voltaje", "value": "380", "unit": "V" }
  ],
  "documents": [
    { "id": "uuid", "name": "Manual Motor", "content_type": "application/pdf" }
  ],
  "bom": [
    { "repuesto_id": "uuid", "part_number": "string", "name": "string", "quantity": 2, "unit": "pcs" }
  ],
  "audit": {
    "created_at": "2024-01-01T00:00:00Z",
    "created_by": "uuid",
    "updated_at": "2024-06-01T00:00:00Z",
    "updated_by": "uuid"
  }
}
```

**Roles**: administrator, technician, auditor

---

## PATCH /assets/{asset_id}

Update asset fields (partial update).

**Response 200**: Updated asset object.
**Response 422**: Attempt to reactivate without clearing blocking conditions.

**Roles**: administrator

---

## POST /assets/{asset_id}/deactivate

Soft-deactivate an asset (set `status = Baja/Inactivo`).

**Request**:
```json
{ "reason": "string" }
```

**Response 200**: Updated asset.
**Response 422**: Asset has open work orders — cannot deactivate.

**Roles**: administrator

---

## GET /assets/{asset_id}/history

Return full version history for an asset (ISO 55000 audit trail).

**Response 200**:
```json
[
  {
    "version": 3,
    "changed_at": "2024-06-01T10:00:00Z",
    "changed_by_email": "admin@plant.com",
    "changes": { "status": { "from": "Activo", "to": "Baja/Inactivo" } }
  }
]
```

**Roles**: administrator, auditor

---

## POST /assets/{asset_id}/documents

Upload a document to an asset.

**Request**: `multipart/form-data` with `file` and `name` fields.
**Response 201**: Document metadata.
**Response 413**: File too large (max 50 MB).

**Roles**: administrator

---

## GET /asset-families

List all asset families with their dynamic attribute definitions.

**Response 200**: Array of `{ id, name, category, attributes: [...] }`.

**Roles**: administrator, technician, auditor

---

## GET /assets/{asset_id}/qr-data

Return minimal asset data for QR/NFC scan result display (no auth required for read if token is embedded in QR URL, or use short-lived token).

**Response 200**:
```json
{
  "id": "uuid",
  "tag": "string",
  "name": "string",
  "status": "Activo",
  "next_maintenance": "2026-04-01",
  "open_work_orders": 1
}
```
