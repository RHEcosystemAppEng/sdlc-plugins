# Repository Impact Map — TC-9007: Add an owner group to Service Catalog records

> Status: **PENDING USER DECISION ON SCOPE CONFLICT.** The universal acceptance criteria below are **not** fully covered by the task set. See "Unresolved scope conflict" before treating TC-9007 as complete.

## Evidence base

- No Serena instance exists for `catalog-service`. The repository structure comes from the Feature description (TC-9007, "Repository Structure: catalog-service"). Every path below is taken from that table. None was guessed.
- No `CONVENTIONS.md` or `docs/testing-readiness.md` is listed for `catalog-service`. So there is no convention enrichment and no testing tasks are generated.

## Shared-artifact producer / consumer analysis (Step 3)

**Shared artifact:** the Service Catalog record (schema and persistence in `src/catalog/store.py`).

| Role | Path | Workflow | Test coverage | Stakeholder scope |
|---|---|---|---|---|
| Schema / persistence | `src/catalog/store.py` | Shared record schema and write/update helpers used by all writers | `tests/catalog/test_store.py` | In scope |
| Producer (primary) | `src/workflows/registration.py` | Initial onboarding: creates the record | `tests/workflows/test_registration.py` | In scope |
| Producer (scheduled/background) | `src/workflows/scheduled_sync.py` | Scheduled provider sync: updates/replaces records | `tests/workflows/test_scheduled_sync.py` | **Excluded by stakeholder** |
| Producer (fallback/recovery) | `src/workflows/fallback_import.py` | Loads previously exported data when provider sync is unavailable | `tests/workflows/test_fallback_import.py` | **Excluded by stakeholder** |
| Producer (on-demand/API) | `src/api/on_demand_refresh.py` (`POST /api/catalog/refresh`) | Operator-requested refresh of a record | `tests/api/test_on_demand_refresh.py` | **Excluded by stakeholder** |
| Consumer | `src/api/catalog_summary.py` | Summary API reads catalog records | `tests/api/test_catalog_summary.py` | In scope |
| Consumer | `src/reports/catalog_export.py` | Downloadable report reads catalog records | `tests/reports/test_catalog_export.py` | In scope |

## Impact map

```
catalog-service:
  changes:
    - Add an optional `ownerGroup` field to the shared Service Catalog record schema in `src/catalog/store.py`. The field must not be required, so existing records and the out-of-scope writers keep working unchanged.
    - Make store update helpers keep the existing `ownerGroup` when an update payload leaves it out, and replace it when a new value is supplied
    - Collect `ownerGroup` during initial registration in `src/workflows/registration.py` and persist it on the created record
    - Expose `ownerGroup` in the catalog summary API response (`src/api/catalog_summary.py`)
    - Include an `ownerGroup` column/field in the downloadable report (`src/reports/catalog_export.py`)
    - Add focused tests for store, registration, summary API and export (`tests/catalog/test_store.py`, `tests/workflows/test_registration.py`, `tests/api/test_catalog_summary.py`, `tests/reports/test_catalog_export.py`)
    - Update operator/API documentation to describe the `ownerGroup` field (Documentation Considerations: Updates)
```

## Unresolved scope conflict (requires user decision)

The stakeholder said this is strictly an onboarding-and-display change and told us not to add files or tests for scheduled sync, fallback import or on-demand refresh. That instruction conflicts with these acceptance criteria and requirements on the shared artifact:

| Feature criterion / requirement | Why the in-scope tasks do not satisfy it | Uncovered paths (source + test) |
|---|---|---|
| AC1: "Every Service Catalog record has an `ownerGroup` value after creation **or update**." | Only registration is planned to supply `ownerGroup`. Records created or replaced by the three excluded writers can have no `ownerGroup`, or have it overwritten. Nothing has verified that those writers go through the store's preserve-on-update helper. | `src/workflows/scheduled_sync.py` / `tests/workflows/test_scheduled_sync.py`; `src/workflows/fallback_import.py` / `tests/workflows/test_fallback_import.py`; `src/api/on_demand_refresh.py` / `tests/api/test_on_demand_refresh.py` |
| AC2: "The summary API and downloadable report display `ownerGroup` for a record **regardless of how that record was populated**." | The consumer tasks render whatever is stored. For records written by the excluded paths, the value may be missing. No test covers records populated through those paths. | Same three source/test pairs as above |
| Requirement 3: "Updates to a service record preserve the current owner group unless a new value is supplied" ("The record may be refreshed after onboarding") | Task 1 adds preserve-on-update semantics to the store helpers. But the update writers are scheduled sync and on-demand refresh, and fallback import may do a full replace. Whether they call that helper or overwrite the record is unverified. | `src/workflows/scheduled_sync.py`, `src/api/on_demand_refresh.py`, `src/workflows/fallback_import.py` and their tests |
| AC3: "Existing catalog population behavior and stable IDs remain unchanged." | This is partially covered: Task 1 keeps `ownerGroup` optional and tests that IDs are stable at the store level. The excluded writers' own tests are not extended to confirm that their behavior and IDs are unchanged. | `tests/workflows/test_scheduled_sync.py`, `tests/workflows/test_fallback_import.py`, `tests/api/test_on_demand_refresh.py` |

**Question for the user/stakeholder.** Choose one:
1. **Expand scope.** Add a task (or tasks) that modifies `src/workflows/scheduled_sync.py`, `src/workflows/fallback_import.py` and `src/api/on_demand_refresh.py` to keep or supply `ownerGroup`, with matching tests in `tests/workflows/test_scheduled_sync.py`, `tests/workflows/test_fallback_import.py` and `tests/api/test_on_demand_refresh.py`. This also covers stable IDs and unchanged population behavior.
2. **Narrow the acceptance criteria.** Amend TC-9007 AC1, AC2 and Requirement 3 so they apply only to records created by registration, and track the other population paths in a follow-up Feature.

Until one of these is chosen, the task set **must not** be presented as satisfying AC1, AC2 or Requirement 3. In line with the stakeholder instruction, the excluded paths appear **only** here as unresolved impact-map paths. They are not in any task's Files to Modify, Files to Create or Test Requirements.

## Excluded requirements

- None were dropped for missing inputs. The excluded population paths above are a **scope conflict**, not a missing-input exclusion. They stay listed as unresolved.

## Workflow mode decision (Step 4.5)

- **Mode: `direct-to-main`**
- Rationale: none of the atomicity indicators apply.
  - Schema migration: the new field is additive and optional. No coordinated migration is needed, and no existing writer breaks if Task 1 merges alone.
  - Breaking API change: none. The summary API gains an additional response field, which is backward compatible.
  - Cross-cutting refactor: none.
  - Tightly coupled components: there is a single repository. Tasks 2 and 3 depend on Task 1, but each PR leaves `main` working.

## Hierarchy / field inheritance

- Epic grouping: `by-sub-feature`, taken from CLAUDE.md Hierarchy Configuration. Step 2.5 issue-type discovery could not run because Jira is offline in this eval, so a level-1 "Epic" type is assumed.
  - Epic A "TC-9007: Owner group capture and persistence": Task 1, Task 2
  - Epic B "TC-9007: Owner group display and documentation": Task 3, Task 4
- Priority: `Major` is inherited from TC-9007 and propagated to all Epics and Tasks.
- fixVersions: the Feature has none, so they are omitted (`fixVersion scope: both` would otherwise propagate them).

---
This comment was AI-generated by [sdlc-workflow/plan-feature](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.
