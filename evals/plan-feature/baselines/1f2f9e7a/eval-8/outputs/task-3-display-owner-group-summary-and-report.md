**Summary:** TC-9007: Show ownerGroup in the catalog summary API and downloadable report
**Epic:** TC-9007: Owner group display and documentation
**Labels:** ai-generated-jira
**Priority:** Major (inherited from TC-9007)
**fixVersions:** (omitted, because TC-9007 has none)

## Repository
catalog-service

## Target Branch
main

## Description
Expose the Service Catalog record's `ownerGroup` in both consumers of the shared catalog: the summary API and the downloadable report. This covers TC-9007 Requirement 2.

Scope note: TC-9007 AC2 requires `ownerGroup` to be displayed "regardless of how that record was populated". These consumers display what is stored. Whether records written by non-registration population paths actually carry `ownerGroup` is an unresolved scope conflict in the TC-9007 impact map, so this task does not by itself satisfy AC2 for those records.

## Files to Modify
- `src/api/catalog_summary.py` — include `ownerGroup` in each record of the summary API response
- `src/reports/catalog_export.py` — add an `ownerGroup` column/field to the downloadable report
- `tests/api/test_catalog_summary.py` — add tests for `ownerGroup` in the summary response
- `tests/reports/test_catalog_export.py` — add tests for `ownerGroup` in the export

## API Changes
- Catalog summary API (served by `src/api/catalog_summary.py`) — MODIFY: each record in the response gains an `ownerGroup` field. This is additive and backward compatible.

## Implementation Notes
- Both consumers read catalog records via `src/catalog/store.py`. Read `ownerGroup` from the record field added in Task 1. Do not derive or default it in the consumer.
- Records that do not yet have an `ownerGroup` (legacy records, or records from writers not covered by this feature) must still be returned and exported. Render the value as `null` in the API response and as an empty cell in the report, following how each module already handles other optional fields. Do not drop the record or raise an error, because AC3 requires existing behavior to stay unchanged. Do not invent a placeholder owner.
- Keep the existing column order in the report and append `ownerGroup`, unless the module defines an explicit column list. In that case, add it there.
- Constraints (docs/constraints.md): §5.1, §5.2, §5.3, §5.4, §5.8 (parity between the two consumers in how a missing value is rendered); §2.1–2.3; §3.1–3.3.

## Reuse Candidates
- Existing record-to-response serialization in `src/api/catalog_summary.py` — extend it with the new field
- Existing record-to-row mapping in `src/reports/catalog_export.py` — extend it with the new column

## Acceptance Criteria
- [ ] The summary API response includes `ownerGroup` for each record, matching the stored value
- [ ] The downloadable report includes an `ownerGroup` column/field for each record, matching the stored value
- [ ] Records with no stored `ownerGroup` are still returned and exported, with a null or empty value and no error
- [ ] All other fields and record IDs in both outputs are unchanged

## Test Requirements
- [ ] `tests/api/test_catalog_summary.py`: a record stored with `ownerGroup` shows up in the summary response with that value
- [ ] `tests/api/test_catalog_summary.py`: a record stored without `ownerGroup` is returned with `ownerGroup: null`, and other fields are unchanged
- [ ] `tests/reports/test_catalog_export.py`: the export contains an `ownerGroup` column/field with the stored value
- [ ] `tests/reports/test_catalog_export.py`: a record without `ownerGroup` is exported with an empty value, and the row count and IDs are unchanged
- [ ] Existing tests in both files pass, with expected outputs updated only for the added field

## Documentation Updates
- Summary API / report reference documentation — describe the new `ownerGroup` field (handled by Task 4)

## Dependencies
- Depends on: Task 1 — Add optional ownerGroup field and preserve-on-update semantics to the Service Catalog store
