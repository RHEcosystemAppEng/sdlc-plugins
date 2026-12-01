# Task 8 — Export comparison as JSON or CSV (non-MVP)

**Summary:** TC-9003: Add Export JSON/CSV dropdown to SBOM comparison page
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Critical (inherited from TC-9003)
**Fix Versions:** RHTPA 1.5.0 (inherited from TC-9003)
**Parent:** none (no Epic-level type discovered)

---

## Repository
trustify-ui

## Target Branch
TC-9003

## Description
Implement the "Export" dropdown in the comparison toolbar (TC-9003 requirement "Export diff as JSON or CSV", marked **non-MVP**) so compliance officers can attach the diff to release documentation. The export is generated client-side from the already-loaded `SbomComparison` — no new backend endpoint.

This task is non-MVP; it can be deprioritised or moved out of the feature branch without affecting the MVP tasks.

## Files to Modify
- `src/pages/SbomComparePage/components/CompareToolbar.tsx` — add the Export `Dropdown` into the slot created in Task 5

## Files to Create
- `src/utils/exportComparison.ts` — `toComparisonJson(comparison)` and `toComparisonCsv(comparison)` serializers plus a `downloadFile(name, mime, content)` helper
- `src/utils/exportComparison.test.ts` — unit tests for the serializers

## Implementation Notes
- Figma: secondary `Dropdown` labelled "Export" with items "Export JSON" and "Export CSV"; **disabled until a comparison result is loaded** (and while loading / on error).
- JSON: pretty-printed `SbomComparison` exactly as returned by the API.
- CSV: one file with a leading `category` column (`added_package`, `removed_package`, `version_change`, `new_vulnerability`, `resolved_vulnerability`, `license_change`) and the union of item fields as columns; RFC 4180 quoting (escape quotes, commas, newlines). Guard against CSV formula injection by prefixing cells beginning with `=`, `+`, `-`, `@` with `'`.
- File name: `sbom-compare-<left>-<right>.<ext>`.
- Download via `Blob` + object URL; revoke the URL after click.

**Backend API contracts:** none new — uses the `SbomComparison` shape from `GET /api/v2/sbom/compare` (trustify-backend `modules/fundamental/src/sbom/model/compare.rs`, Task 2) already typed in `src/api/models.ts` (Task 4). Verify the field list against the backend repo during implementation using the implement-task cross-repo API verification step.

Per CONVENTIONS.md §Component library: use PF5 `Dropdown` / `MenuToggle`.
Applies: task modifies `src/pages/SbomComparePage/components/CompareToolbar.tsx` matching the convention's `.tsx` UI component scope.

Per CONVENTIONS.md §Naming: camelCase utility module `exportComparison.ts` under `src/utils/`.
Applies: task creates `src/utils/exportComparison.ts` matching the convention's utility naming scope.

Per CONVENTIONS.md §Testing: Vitest unit tests for the serializers.
Applies: task creates `src/utils/exportComparison.test.ts` matching the convention's Vitest test scope.

**Project constraints (docs/constraints.md):** §1 (1.4, 1.5), §2 (2.1–2.3), §3 (`--base TC-9003`, 3.2, 3.3), §5 (5.1–5.8).

## Reuse Candidates
- `src/utils/formatDate.ts` — existing utility module pattern (and for an export timestamp if added)
- `src/api/models.ts::SbomComparison` — type from Task 4

## Acceptance Criteria
- [ ] Export dropdown is disabled until a comparison has loaded successfully
- [ ] "Export JSON" downloads the comparison JSON matching the API response
- [ ] "Export CSV" downloads a CSV containing every entry from all six categories with a `category` column
- [ ] CSV values containing commas, quotes, or newlines are correctly quoted; formula-leading cells are neutralised

## Test Requirements
- [ ] Unit test: JSON serializer round-trips the fixture
- [ ] Unit test: CSV row count equals the total number of diff entries + header
- [ ] Unit test: CSV quoting and formula-injection escaping
- [ ] Component test: dropdown disabled before load, enabled after

## Verification Commands
- `npx vitest run src/utils/exportComparison.test.ts` — tests pass

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9003 from main
- Depends on: Task 6 — Render SBOM diff sections (tables, count badges, critical highlight, virtualization)
