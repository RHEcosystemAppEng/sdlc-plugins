**Summary:** TC-9007: Add optional ownerGroup field and preserve-on-update semantics to the Service Catalog store
**Epic:** TC-9007: Owner group capture and persistence
**Labels:** ai-generated-jira
**Priority:** Major (inherited from TC-9007)
**fixVersions:** (omitted, because TC-9007 has none)

## Repository
catalog-service

## Target Branch
main

## Description
Add an `ownerGroup` field to the shared Service Catalog record schema and persistence helpers. Registration (Task 2) can then store the owning group, and the summary API and report (Task 3) can read it. The field must be optional at the schema/persistence level so that existing records and other catalog writers keep working unchanged (TC-9007 AC3). Store update helpers must keep the existing `ownerGroup` when an update does not supply one (TC-9007 Requirement 3).

Scope note: this task only changes the shared store. Whether non-registration writers populate or preserve `ownerGroup` is an **unresolved scope conflict** recorded in the TC-9007 impact map. This task does not by itself satisfy TC-9007 AC1, AC2 or Requirement 3 for those writers.

## Files to Modify
- `src/catalog/store.py` — add optional `ownerGroup` to the catalog record schema; make the create helper accept it; make update helpers keep the stored value when the payload omits `ownerGroup` and replace it when a new value is supplied
- `tests/catalog/test_store.py` — add persistence tests for `ownerGroup`

## Implementation Notes
- `src/catalog/store.py` is the single shared schema and persistence module for Service Catalog records, so add the field there rather than in individual workflows.
- Do **not** make `ownerGroup` a required/non-null field and do not reject records without it. Other writers of this shared store do not supply it today, and a hard requirement would change existing population behavior (AC3).
- Preserve-on-update: in the existing update/upsert helper(s), merge the incoming payload over the stored record so that a missing `ownerGroup` key (or `None`, if that is how the existing helpers mean "not supplied") keeps the stored value. Follow whatever omission semantics the existing helpers already use for other optional fields.
- Do not change how record IDs are generated or matched. Stable IDs must remain unchanged (AC3).
- Constraints (docs/constraints.md): §5.1 (only change the files listed), §5.2 (inspect `store.py` before modifying), §5.4 (extend the existing persistence helpers, don't add parallel ones), §2.1–2.3 (commit footer `Implements <task-key>`, Conventional Commits, `Assisted-by:` trailer), §3.1–3.3 (branch named after the task key, PR `--base main`, PR link posted to Jira).

## Reuse Candidates
- `src/catalog/store.py` (existing record schema and create/update persistence helpers) — extend them with the new field instead of adding a separate owner-group store

## Acceptance Criteria
- [ ] The Service Catalog record schema in `src/catalog/store.py` includes an optional `ownerGroup` field
- [ ] Creating a record with `ownerGroup` persists it, and the value is returned when the record is read back
- [ ] Updating a record without supplying `ownerGroup` keeps the previously stored `ownerGroup`
- [ ] Updating a record with a new `ownerGroup` replaces the stored value
- [ ] Records created without `ownerGroup` are still accepted and persisted as before (no new validation failure)
- [ ] Record IDs are unchanged by create/update calls that include or omit `ownerGroup`

## Test Requirements
- [ ] `tests/catalog/test_store.py`: create with `ownerGroup`, then read back and assert the value
- [ ] `tests/catalog/test_store.py`: update without `ownerGroup`, then assert the original value is kept
- [ ] `tests/catalog/test_store.py`: update with a new `ownerGroup`, then assert the value is replaced
- [ ] `tests/catalog/test_store.py`: create without `ownerGroup` succeeds and behaves exactly as before (backward compatibility)
- [ ] `tests/catalog/test_store.py`: record ID is the same before and after an update that changes or omits `ownerGroup`
- [ ] Existing tests in `tests/catalog/test_store.py` pass unchanged

## Dependencies
- None
