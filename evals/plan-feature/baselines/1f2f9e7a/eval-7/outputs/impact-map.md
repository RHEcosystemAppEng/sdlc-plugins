# Repository Impact Map — TC-9007: Add an owner group to Service Catalog records

> This file is also the content of the impact map comment posted to TC-9007 (Step 4), with the
> workflow mode decision (Step 4.5) appended.

## Scope conflict: needs stakeholder confirmation

The stakeholder sees this as mainly an onboarding change and wants a small plan (one task if
practical). The Feature's acceptance criteria are about the **shared Service Catalog record**,
not only the onboarding flow:

- AC1: "Every Service Catalog record has an `ownerGroup` value after creation **or update**."
- AC2: "The summary API and downloadable report display `ownerGroup` for a record
  **regardless of how that record was populated**."
- AC3: "Existing catalog population behavior and stable IDs remain unchanged."

The repository has **four** workflows that write the shared record, not one. If only
`src/workflows/registration.py` changes, records written or rewritten by the other three paths
can lose `ownerGroup` or never get it. Then AC1 and AC2 are not met:

| Writer path | Kind | Source | Test | What happens if left out |
|---|---|---|---|---|
| Registration (onboarding) | Primary create | `src/workflows/registration.py` | `tests/workflows/test_registration.py` | — (the focus of the Feature) |
| Scheduled sync | Background create/update | `src/workflows/scheduled_sync.py` | `tests/workflows/test_scheduled_sync.py` | A sync refresh could overwrite or drop `ownerGroup` (breaks AC1 "after update" and Requirement 3 "preserve unless new value supplied") |
| Fallback import | Fallback/recovery create/replace | `src/workflows/fallback_import.py` | `tests/workflows/test_fallback_import.py` | Records restored from older exports have no `ownerGroup`, and a re-import can replace records without it (breaks AC1/AC2) |
| On-demand refresh (`POST /api/catalog/refresh`) | Manual/API update | `src/api/on_demand_refresh.py` | `tests/api/test_on_demand_refresh.py` | An operator refresh could clear `ownerGroup` (breaks AC1 and Requirement 3) |

**Planning decision (made without asking, as the eval requires):** nothing in the stakeholder
guidance actually **excludes** a path. It sets an emphasis ("focus on onboarding") and a
preference ("keep it small, single task if practical"). Step 3 of the skill says an alternate
writer must not be treated as irrelevant just because the Feature emphasizes a primary workflow.
So the plan covers **every** writer and consumer of the shared record. It keeps the plan small by
putting the whole implementation in **one task**: one repository, one schema field, and one
shared merge rule applied at each writer. The only other task is the documentation task, which the
Feature's Documentation Considerations section requires.

**Action requested from the stakeholder:** confirm that all four writer paths are in scope. If
the stakeholder decides to **exclude** scheduled sync, fallback import, or on-demand refresh,
then AC1 and AC2 become **unresolved** (see "Unresolved if scope is narrowed" below). The excluded
paths would then come out of Task 1's Files to Modify and Test Requirements. A task set that
changes only `registration.py` would satisfy the onboarding requirement alone, and the plan must
not present it as satisfying AC1 or AC2.

## Shared-artifact lifecycle trace (Step 3)

**Artifact:** Service Catalog record (schema and persistence in `src/catalog/store.py`, tested by
`tests/catalog/test_store.py`).

**Producers / writers:**
1. `src/workflows/registration.py`: initial registration (primary create path; `ownerGroup` is collected here)
2. `src/workflows/scheduled_sync.py`: scheduled provider sync (background create/update)
3. `src/workflows/fallback_import.py`: loads previously exported data when provider sync is unavailable (fallback/recovery)
4. `src/api/on_demand_refresh.py`: `POST /api/catalog/refresh`, operator-requested refresh (manual/API)

**Consumers / readers:**
1. `src/api/catalog_summary.py`: summary API (tests: `tests/api/test_catalog_summary.py`)
2. `src/reports/catalog_export.py`: downloadable report (tests: `tests/reports/test_catalog_export.py`)

Note: `catalog_export.py` is both a consumer and, through its exported output, the **input** to
`fallback_import.py`. So the round trip export → fallback import must keep `ownerGroup`.

**Evidence basis:** the repository structure table in the Feature description. The
`catalog-service` repository is not in the Repository Registry and has no Serena instance or local
checkout, so no symbol-level inspection was possible. `CONVENTIONS.md` and
`docs/testing-readiness.md` could not be checked. No testing tasks were generated, and no
convention enrichment was applied.

## Impact map

```
catalog-service:
  changes:
    - Add an ownerGroup field to the shared Service Catalog record schema, with one persistence/merge rule: keep the existing ownerGroup on update unless a new non-empty value is supplied, and never persist a record without an ownerGroup (src/catalog/store.py)
    - Collect ownerGroup during initial registration and persist it on the new record (src/workflows/registration.py)
    - Scheduled sync applies the shared merge rule so provider refreshes keep ownerGroup and do not change IDs or other sync behavior (src/workflows/scheduled_sync.py)
    - Fallback import reads ownerGroup from exported data when present, and applies the shared rule for older exports without it (src/workflows/fallback_import.py)
    - On-demand refresh (POST /api/catalog/refresh) accepts an optional ownerGroup and otherwise keeps the existing value (src/api/on_demand_refresh.py)
    - Summary API includes ownerGroup in each record (src/api/catalog_summary.py)
    - Downloadable report includes an ownerGroup column/field (src/reports/catalog_export.py)
    - Tests for the store rule, each of the four writer paths, both consumers, stable IDs on every writer path, and export → fallback-import round trip
    - Documentation: catalog records can be populated through registration, scheduled sync, fallback import, or on-demand refresh, and all paths use the same catalog contract, including ownerGroup
```

## Requirement → coverage matrix

| Feature requirement / AC | Covered by | Paths |
|---|---|---|
| Registered record includes `ownerGroup` (Req 1) | Task 1 | `registration.py`, `store.py` |
| Summary API and report show `ownerGroup` (Req 2, AC2) | Task 1 | `catalog_summary.py`, `catalog_export.py`, plus all four writers so every population path produces the field |
| Updates keep the owner group unless a new value is supplied (Req 3) | Task 1 | `store.py` merge rule, applied in `scheduled_sync.py`, `fallback_import.py`, `on_demand_refresh.py` (and `registration.py` if it re-registers) |
| Focused tests for onboarding and display (Req 4) | Task 1 | Onboarding and display tests, **plus** writer-path tests needed for AC1/AC2 |
| Every record has `ownerGroup` after creation or update (AC1) | Task 1 | All four writers + `store.py` validation |
| Display regardless of population path (AC2) | Task 1 | Consumer tests seeded from each writer path |
| Existing population behavior and stable IDs unchanged (AC3) | Task 1 | Stable-ID tests for each writer path; existing writer tests unchanged and still passing |
| Documentation Considerations (Updates) | Task 2 | Documentation |

## Unresolved if scope is narrowed

These items are **resolved in the current plan**. They become unresolved only if the stakeholder
explicitly removes the paths from scope:

- AC1 for records created or updated by `src/workflows/scheduled_sync.py`
  (coverage gap: `tests/workflows/test_scheduled_sync.py` would have no `ownerGroup` preservation test)
- AC1/AC2 for records restored by `src/workflows/fallback_import.py`
  (coverage gap: `tests/workflows/test_fallback_import.py`; no export → import round-trip test)
- AC1 and Requirement 3 for records refreshed through `src/api/on_demand_refresh.py`
  (coverage gap: `tests/api/test_on_demand_refresh.py`)

## Open questions (do not block the plan; implementer should confirm)

1. **Default for records created without a source value.** Scheduled sync, or fallback import of
   an older export, may create a record whose source has no owner group. AC1 still requires a
   value. The plan specifies one shared default constant in `src/catalog/store.py`, proposed value
   `"unassigned"`, applied only when no existing or supplied value is available. The stakeholder
   should confirm the value.
2. **Backfill of existing records.** AC1 covers records "after creation or update". Records never
   touched again would have no stored `ownerGroup`. The plan makes both consumers show the shared
   default for such legacy records rather than failing or omitting the field. No migration or
   backfill job is planned. Raise a follow-up if one is wanted.

## Excluded requirements

None. Every Feature requirement and acceptance criterion maps to Task 1 or Task 2.

## Workflow mode decision (Step 4.5)

- **Mode:** `direct-to-main`
- **Rationale:** no atomicity indicators. All implementation is in one task (Task 1), so no
  schema change, API contract change, or refactor is split across tasks. The documentation task
  (Task 2) depends on Task 1 but does not break `main` if merged later. The `POST
  /api/catalog/refresh` change is additive (an optional field), and the summary/report gain a field
  without removing any.

---

This comment was AI-generated by [sdlc-workflow/plan-feature](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.
