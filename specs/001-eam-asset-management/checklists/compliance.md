# Compliance & Audit Trail Checklist: Gestión de Activos Industriales (EAM)

**Purpose**: Author self-review sanity gate — validates that compliance-related requirements are specific enough to implement without ambiguity. Each item represents a decision that would materially change data model design, state machine logic, RBAC enforcement, or KPI service implementation if left unresolved.
**Created**: 2026-03-09
**Feature**: ../spec.md
**Depth**: Lightweight pre-implementation sanity (blocking issues only)
**Audience**: Author self-review

---

## Audit Trail

- [x] CHK001 Is the complete list of entities that must be versioned via SQLAlchemy-Continuum confirmed (Asset, WorkOrder, MaintenancePlan, Plant, Area — any others)? Unresolved → wrong set of `__versioned__` declarations. [Completeness, Spec §FR-022]
- [x] CHK002 Is the audit trail retention period defined (months/years per entity)? Unresolved → no basis for a data archival or purge policy in the schema. [Completeness, Gap]
- [x] CHK003 Is "who can query audit history" specified per role — or does it inherit general RBAC rules? Unresolved → `GET /assets/{id}/history` endpoint role guard is ambiguous. [Clarity, Spec §FR-022, §FR-017]

---

## Failure Mode Recording (ISO 14224)

- [x] CHK004 Is failure mode recording **mandatory** before a corrective WO can transition to `completed`, or is it optional? Unresolved → `WorkOrderService.transition()` validation logic differs significantly. [Clarity, Spec §FR-013, §FR-011]
- [x] CHK005 Are failure modes free-text or must they conform to a predefined catalog (ISO 14224 taxonomy or project-defined list)? Unresolved → `FailureMode` data model structure and DB schema differ. [Completeness, Spec §FR-013]

---

## State Machine & Data Immutability

- [x] CHK006 Are closed work order fields locked after `status = closed` — and if so, which fields remain editable (e.g., result_notes only, or nothing)? Unresolved → `PATCH /work-orders/{id}` validation rules cannot be implemented. [Clarity, Gap]
- [x] CHK007 Are there any Asset fields that must be immutable after first save (e.g., `tag`, `install_date`)? Unresolved → `AssetService.update()` guard conditions undefined. [Completeness, Gap]

---

## RBAC & Data Segregation

- [x] CHK008 Is the multi-plant segregation guarantee defined as "HTTP 403 on any cross-plant resource request for a plant-scoped user"? Unresolved → `require_plant` dependency implementation has no enforceable specification. [Clarity, Spec §FR-024]
- [x] CHK009 Can **Auditors** download CSV cost reports (GET /reports/costs?format=csv), or is CSV export restricted to Administrators? Unresolved → `require_*` role guard on the reports endpoint is undefined. [Clarity, Spec §FR-018, §FR-020]

---

## KPI & Cost Calculations

- [x] CHK010 Is the MTBF/MTTR calculation formula confirmed as: failure_start = `reported_at`, repair_end = `completed_at`, corrective WOs only, minimum 3 failures — with no additional exclusion rules? Unresolved → `KPIService` SQL query cannot be finalized against the SC-004 ≤5% accuracy target. [Measurability, Spec §SC-004]
- [x] CHK011 Is the cost report formula confirmed as `Σ(LaborEntry.hours × hourly_rate) + Σ(SparePartUsage.quantity × unit_cost_at_use)` with no tax, overhead, or indirect cost additions? Unresolved → `ReportService` cannot produce results verifiable against the SC-005 ≤2% threshold. [Measurability, Spec §SC-005]

---

## Alerting

- [x] CHK012 Is the warranty expiry alert lead-time specified (e.g., trigger when `warranty_expiry ≤ today + 30 days`)? Unresolved → `AlertService.detect_warranty_expiry()` threshold cannot be hardcoded. [Clarity, Spec §FR-016]
- [x] CHK013 Is there a deduplication rule for recurring alerts — e.g., do not re-trigger a `stock_low` or `maintenance_due` alert for the same entity within a cooldown window? Unresolved → Celery beat task will spam alerts on every daily run. [Completeness, Gap]

---

## Notes

- Check items off as completed: `[x]`
- Items marked `[Gap]` require adding a requirement to spec.md or explicitly declaring out of scope
- Items marked `[Clarity]` require quantifying or disambiguating existing spec text
- All 13 items resolved 2026-03-09 via compliance review session in spec.md Clarifications
- This is a sanity check, not an exhaustive compliance audit — the formal compliance review is a separate activity
