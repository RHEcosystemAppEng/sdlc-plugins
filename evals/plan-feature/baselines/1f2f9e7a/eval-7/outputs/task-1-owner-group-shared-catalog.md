# Task 1 — Add ownerGroup to the shared Service Catalog record across all writers and readers

**Summary:** TC-9007: Add ownerGroup to Service Catalog records across all population paths and displays
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Major (inherited from TC-9007)
**fixVersions:** omitted (TC-9007 has none)
**Parent / Epic:** see summary-comment.md (Epic grouping depends on Step 2.5 issue-type discovery)

---

## Repository
catalog-service

## Target Branch
main

## Description
Add an `ownerGroup` field to the shared Service Catalog record so that users can see who owns
each service in the summary API and the downloadable report (TC-9007).

The Feature focuses on onboarding (initial registration), but its acceptance criteria apply to
the **shared** record: every record must have `ownerGroup` after creation **or update**, and
both displays must show it **regardless of how the record was populated**. Four workflows
populate the record: registration, scheduled sync, fallback import, and on-demand refresh. This
task therefore:

1. Adds the field and one merge/validation rule to the shared store.
2. Collects `ownerGroup` during onboarding (registration).
3. Makes the three other writers (scheduled sync, fallback import, on-demand refresh) apply the
   same rule, so they keep `ownerGroup` and never drop it.
4. Shows `ownerGroup` in the summary API and the downloadable report.

To keep the plan small, all of this is one task: one field and one shared rule, applied at
each call site. Existing population behavior and stable record IDs must not change.

Scope note: the stakeholder asked to keep the change small and focused on onboarding. The other
writer paths are included because AC1 and AC2 cannot be met without them (see the TC-9007 impact
map comment). If the stakeholder explicitly excludes any writer path, remove it from this task
and mark the matching acceptance criterion as unresolved on TC-9007. Do not ship
registration-only coverage as satisfying AC1/AC2.

## Files to Modify
- `src/catalog/store.py` — add `ownerGroup` to the record schema; add one shared merge helper (keep the existing value unless a new non-empty value is supplied; apply the default when creating a record with no value); reject persisting a record with a missing or empty `ownerGroup`
- `src/workflows/registration.py` — accept `ownerGroup` as onboarding input and persist it on the new record through the store helper
- `src/workflows/scheduled_sync.py` — route sync create/update through the store merge helper so a provider refresh keeps `ownerGroup` (or takes a provider-supplied value) without changing IDs or other synced fields
- `src/workflows/fallback_import.py` — read `ownerGroup` from exported data when present; for older exports without it, keep any existing stored value or apply the shared default
- `src/api/on_demand_refresh.py` — accept an optional `ownerGroup` in the `POST /api/catalog/refresh` request; otherwise keep the existing value through the store helper
- `src/api/catalog_summary.py` — include `ownerGroup` in each record of the summary response; show the shared default for legacy records with no stored value
- `src/reports/catalog_export.py` — include an `ownerGroup` column/field in the downloadable report, in a form `fallback_import.py` can read back
- `tests/catalog/test_store.py` — store schema, merge rule, and validation tests
- `tests/workflows/test_registration.py` — onboarding tests
- `tests/workflows/test_scheduled_sync.py` — sync preservation and stable-ID tests
- `tests/workflows/test_fallback_import.py` — fallback import and round-trip tests
- `tests/api/test_on_demand_refresh.py` — refresh API tests
- `tests/api/test_catalog_summary.py` — summary display tests
- `tests/reports/test_catalog_export.py` — report display tests

## API Changes
- `POST /api/catalog/refresh` — MODIFY: request accepts an optional `ownerGroup` string; when omitted, the record's existing `ownerGroup` is kept. Existing request/response fields and behavior are unchanged.
- Catalog summary API (served by `src/api/catalog_summary.py`) — MODIFY: each record in the response gains an `ownerGroup` field. Additive only; no fields removed or renamed.

## Implementation Notes
- **Single source of truth for the rule.** Put the merge logic in `src/catalog/store.py` once,
  for example a helper that takes the existing record (or none) and the incoming
  `ownerGroup` (or none) and returns the value to persist. All four writers call it. Do not
  re-implement "preserve unless supplied" separately in each writer: that duplication is exactly
  what lets one path drift and silently drop the field.
- **Merge rule:**
  - Incoming non-empty value → use it.
  - Incoming value absent or empty and an existing record has a value → keep the existing value.
  - No incoming value and no existing value (new record from sync or an older export) → use the
    shared default constant defined in `store.py` (proposed `"unassigned"`; stakeholder to
    confirm, see impact map open question 1).
- **Fail-closed persistence.** The store's persistence helper must refuse to write a record whose
  `ownerGroup` is missing or empty after merging (raise or return an error; do not silently store
  `None` or `""`). This turns a writer that forgets to call the helper into a test failure instead
  of a silently incomplete record. Because the merge rule always produces a value for valid inputs,
  this guard does not change existing population behavior.
- **Registration (`src/workflows/registration.py`):** this is where `ownerGroup` is first collected
  (Requirement 1). Pass it through to the store helper.
- **Scheduled sync (`src/workflows/scheduled_sync.py`):** the provider may not supply an owner
  group. Make sure the sync update merges into the existing record and does not rebuild it from
  provider data alone; otherwise `ownerGroup` is lost on every scheduled run. Do not change ID
  derivation, matching, or the set of other fields synced.
- **Fallback import (`src/workflows/fallback_import.py`):** reads data written by
  `src/reports/catalog_export.py`. Exports made before this change lack `ownerGroup`; import must
  tolerate that (keep the existing value or apply the default) and must not fail the import.
- **On-demand refresh (`src/api/on_demand_refresh.py`):** treat `ownerGroup` as optional input
  and pass it to the store helper; an operator refresh without it must not clear the value.
- **Consumers (`src/api/catalog_summary.py`, `src/reports/catalog_export.py`):** read `ownerGroup`
  from the record. For legacy records with no stored value, show the shared default constant from
  `store.py` rather than omitting the field, so the display is consistent regardless of population
  path (AC2).
- **Stable IDs (AC3):** none of the writer changes may alter how record IDs are created or matched.
- Repository analysis was limited to the Feature's repository structure table (`catalog-service`
  is not in the Repository Registry and has no Serena instance). Inspect each file before changing
  it and follow the existing persistence and test patterns found there (e.g., how
  `tests/catalog/test_store.py` builds fixtures).
- Constraints from `docs/constraints.md`:
  - §1.4 / §5.1: keep changes scoped to the files listed above, with no unrelated refactoring.
  - §1.5 / §5.2: inspect code before modifying it.
  - §5.3 / §5.4: follow the patterns in these notes and reuse the single store helper instead of duplicating logic.
  - §5.6: trace the field through its full lifecycle (onboarding input / sync / import / refresh → store → summary API / report → export → import).
  - §5.8: check the four writers for parity in how they handle `ownerGroup`.
  - §5.9–5.13: parameterize writer-path tests where siblings use parameterization; doc comments on every new test; given-when-then comments on non-trivial tests.
  - §2.1–2.3: Conventional Commits, Jira ID footer (e.g., `Implements TC-XXXX`), `Assisted-by:` trailer.
  - §3.1–3.3: branch named after the task's Jira ID; PR with `--base main`; post the PR link on the Jira task.

## Reuse Candidates
- `src/catalog/store.py` (existing persistence helpers) — extend the existing create/update helpers with the `ownerGroup` merge rule instead of adding a separate write path
- `src/workflows/registration.py` (existing input handling) — model `ownerGroup` collection on how other onboarding fields are collected and passed to the store
- `tests/catalog/test_store.py` (existing fixtures) — reuse record fixtures/builders for the new store and writer-path tests

## Acceptance Criteria
- [ ] The Service Catalog record schema in `src/catalog/store.py` includes `ownerGroup`
- [ ] Registration persists the `ownerGroup` collected during onboarding on the new record
- [ ] Scheduled sync keeps the existing `ownerGroup` when the provider supplies none, uses a provider-supplied non-empty value when one is given, and applies the shared default for newly created records with no value
- [ ] Fallback import keeps `ownerGroup` from exported data that includes it, and for exports without it keeps any existing stored value or applies the shared default; import of older exports does not fail
- [ ] `POST /api/catalog/refresh` accepts an optional `ownerGroup`; a refresh without it keeps the existing value; a refresh with a non-empty value updates it
- [ ] The store refuses to persist a record with a missing or empty `ownerGroup` (fails closed instead of storing `None`/`""`)
- [ ] After creation or update through any of the four writer paths, the stored record has a non-empty `ownerGroup`
- [ ] The summary API returns `ownerGroup` for every record, whichever path populated it (including legacy records, which show the shared default)
- [ ] The downloadable report includes `ownerGroup` for every record, whichever path populated it
- [ ] A record exported by `catalog_export.py` and re-imported by `fallback_import.py` keeps its `ownerGroup`
- [ ] Record IDs are unchanged by registration, scheduled sync, fallback import, and on-demand refresh (stable IDs preserved)
- [ ] Existing tests for all four writers and both consumers still pass without changing their existing assertions (existing population behavior unchanged)

## Test Requirements
- [ ] `tests/catalog/test_store.py`: merge rule — supplied value wins; absent/empty supplied value keeps existing; no value anywhere gives the shared default
- [ ] `tests/catalog/test_store.py`: persisting a record with a missing or empty `ownerGroup` is rejected (fail-closed test drives the empty path and asserts the error)
- [ ] `tests/workflows/test_registration.py`: registering a service with an `ownerGroup` stores it on the new record; record ID generation is unchanged
- [ ] `tests/workflows/test_scheduled_sync.py`: a sync run over an existing record whose provider data has no owner group keeps the stored `ownerGroup`; the record ID and other synced fields match pre-change behavior
- [ ] `tests/workflows/test_scheduled_sync.py`: a sync that creates a new record with no provider owner group stores the shared default
- [ ] `tests/workflows/test_fallback_import.py`: importing exported data that contains `ownerGroup` restores it; importing an older export without `ownerGroup` succeeds and keeps the existing value or applies the default; record IDs are unchanged
- [ ] `tests/workflows/test_fallback_import.py` (or `tests/reports/test_catalog_export.py`): round trip — export a record with `ownerGroup` via `catalog_export.py`, import via `fallback_import.py`, and assert the value survives
- [ ] `tests/api/test_on_demand_refresh.py`: `POST /api/catalog/refresh` without `ownerGroup` keeps the existing value; with a new value it updates; the record ID is unchanged
- [ ] `tests/api/test_catalog_summary.py`: summary API returns `ownerGroup` for records populated by each writer path (registration, scheduled sync, fallback import, on-demand refresh), parameterized by path if sibling tests use parameterization, and returns the default for a legacy record with no stored value
- [ ] `tests/reports/test_catalog_export.py`: the downloadable report includes `ownerGroup` for records populated by each writer path and for a legacy record

## Verification Commands
- `pytest tests/catalog tests/workflows tests/api tests/reports` — all tests pass, including the new `ownerGroup` tests for each writer and consumer

## Documentation Updates
- API documentation for `POST /api/catalog/refresh` and the catalog summary response (if present in the repository) — document the optional `ownerGroup` request field and the new response field

## Dependencies
- None
