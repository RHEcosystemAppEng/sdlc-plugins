# Task 6 — Update internal architecture documentation for the advisory status enum schema change

**Summary:** TC-9005: Docs — update internal architecture docs for the advisory.status enum column
**Issue type:** Task
**Parent (Epic):** Epic 3 — TC-9005: Delivery coordination and documentation
**Labels:** ai-generated-jira
**Priority:** High (inherited from TC-9005)
**Fix Versions:** RHTPA 2.0.0 (inherited from TC-9005; fixVersion scope = both)

---

## Repository
trustify-backend

## Target Branch
TC-9005

## Description
Update the internal architecture documentation to reflect the TC-9005 schema change (Feature TC-9005: "Drop status table and migrate to enum column").

**What changed:**
- The `advisory_status` lookup table and the `advisory.status_id` foreign key are removed.
- Advisory lifecycle status is now stored directly in the `advisory.status` column, typed by the PostgreSQL enum `advisory_status_enum` (`New`, `Analyzing`, `Fixed`, `Rejected`) and mapped in SeaORM as `entity::advisory::AdvisoryStatus`.
- Advisory queries (list, get, search) no longer join a lookup table.
- The ingestion pipeline writes enum values directly and rejects unknown statuses.
- The public API response shape is unchanged.

**Doc impact type:** Updates to existing content (Minor). The Feature's Documentation Considerations say to "update internal architecture docs to reflect schema change". No external API documentation changes are needed. Reference material: SeaORM enum mapping documentation.

The implementer decides which internal documentation files to update. In the analyzed repository the candidates are `README.md` and `CONVENTIONS.md` at the repo root; no dedicated architecture doc was found. If the team keeps its architecture docs elsewhere, update those instead.

## Acceptance Criteria
- [ ] Internal architecture documentation describes `advisory.status` as an `advisory_status_enum` column with the four values, and no longer mentions the `advisory_status` table or `status_id` FK
- [ ] Documentation notes that adding a new status now requires a migration (`CREATE TYPE` / `ALTER TYPE ... ADD VALUE`) plus a matching `AdvisoryStatus` variant, instead of inserting a lookup-table row
- [ ] No external/public API documentation is changed, because the response shape is unchanged
- [ ] SeaORM enum mapping documentation is referenced where the enum mapping is described

## Test Requirements
- [ ] Review the updated docs against the merged implementation (Tasks 2–5): the enum name, values, column name, and entity type name match the code exactly
- [ ] Verify that no remaining references to `advisory_status` table / `status_id` exist in the internal docs (e.g., `grep -rn "advisory_status\b\|status_id" README.md CONVENTIONS.md docs/` returns nothing stale)
- [ ] Confirm the documentation is consistent with the observed API behavior (status still returned as a string)

## Dependencies
- Depends on: Task 2 — Migration
- Depends on: Task 3 — Entity
- Depends on: Task 4 — Queries
- Depends on: Task 5 — Ingestion
