# Task 4 — Add SBOM comparison API types, client function, and React Query hook

**Summary:** TC-9003: Add SBOM comparison API types, compareSboms() and useSbomComparison hook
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
Add the frontend data layer for the SBOM comparison view (TC-9003): TypeScript types for the new backend diff response, a typed REST function that calls `GET /api/v2/sbom/compare`, a React Query hook consumed by the comparison page, and MSW mocks so UI tasks (5–8) can be developed and tested before the backend lands on the feature branch.

The endpoint is new, so it is not covered by any existing client function; this task performs a manual REST call through the shared Axios client.

## Files to Modify
- `src/api/models.ts` — add `SbomComparison`, `PackageDiffEntry`, `VersionChange`, `VersionDirection`, `NewVulnerability`, `ResolvedVulnerability`, `LicenseChange` interfaces
- `src/api/rest.ts` — add `compareSboms(left: string, right: string): Promise<SbomComparison>`
- `tests/mocks/handlers.ts` — add an MSW handler for `GET /api/v2/sbom/compare`

## Files to Create
- `src/hooks/useSbomComparison.ts` — `useQuery` hook keyed by `["sbom-compare", left, right]`, `enabled` only when both IDs are set
- `tests/mocks/fixtures/sbom-compare.json` — mock diff response containing entries in all six categories, including at least one `critical` new vulnerability and >100 added packages for virtualization tests
- `src/hooks/useSbomComparison.test.ts` — hook unit tests

## Implementation Notes
**Backend API contracts:**
- `GET /api/v2/sbom/compare?left={id1}&right={id2}` — query params `left: string`, `right: string` (SBOM IDs). Response 200:
  ```ts
  interface SbomComparison {
    added_packages: PackageDiffEntry[];      // { name: string; version: string; license: string; advisory_count: number }
    removed_packages: PackageDiffEntry[];
    version_changes: VersionChange[];        // { name: string; left_version: string; right_version: string; direction: "upgrade" | "downgrade" }
    new_vulnerabilities: NewVulnerability[]; // { advisory_id: string; severity: string; title: string; affected_package: string }
    resolved_vulnerabilities: ResolvedVulnerability[]; // { advisory_id: string; severity: string; title: string; previously_affected_package: string }
    license_changes: LicenseChange[];        // { name: string; left_license: string; right_license: string }
  }
  ```
  Errors: 400 when a param is missing, 404 when an SBOM ID does not exist. Defined in `modules/fundamental/src/sbom/endpoints/compare.rs` (handler) and `modules/fundamental/src/sbom/model/compare.rs` (struct) in trustify-backend — created by Tasks 2–3.
- `GET /api/v2/sbom` — existing list endpoint returning `PaginatedResults<SbomSummary>` (`{ items: SbomSummary[], total: number }`), defined in `modules/fundamental/src/sbom/endpoints/list.rs`; already wrapped by `fetchSboms()` / `useSboms` — used by the selectors in Task 5, no change here.

Verify these contracts against the backend repo during implementation using the implement-task cross-repo API verification step (the compare endpoint will exist on the `TC-9003` branch of trustify-backend once Task 3 merges).

- Keep field names snake_case in the TS interfaces to match the wire format (consistent with how existing interfaces in `src/api/models.ts` mirror backend JSON — verify).
- **Fail-closed:** `compareSboms` must let Axios reject on 4xx/5xx; the hook must surface `isError` / `error` rather than coercing failures to an empty `SbomComparison`. An empty diff must only be rendered when the backend actually returned empty arrays.
- Set a sensible `staleTime` (comparisons of immutable SBOMs do not change).

Per CONVENTIONS.md §API layer: call the endpoint through the Axios instance in `src/api/client.ts`, add the typed function to `src/api/rest.ts`, and wrap it in a hook under `src/hooks/`.
Applies: task modifies `src/api/rest.ts` matching the convention's `src/api/` + `src/hooks/` API layer scope.

Per CONVENTIONS.md §State management: use React Query (`useQuery`) for the comparison result; do not introduce other global state.
Applies: task creates `src/hooks/useSbomComparison.ts` matching the convention's React Query hook (`.ts`) scope.

Per CONVENTIONS.md §Naming: camelCase for the hook (`useSbomComparison`) and API function (`compareSboms`).
Applies: task creates `src/hooks/useSbomComparison.ts` matching the convention's hook/utility naming scope.

Per CONVENTIONS.md §Testing: Vitest + React Testing Library for the hook test; MSW for API mocking via `tests/mocks/handlers.ts`.
Applies: task creates `src/hooks/useSbomComparison.test.ts` matching the convention's Vitest/MSW test scope.

**Project constraints (docs/constraints.md):**
- §1: scope changes to this task; inspect before modifying (1.4, 1.5).
- §2: Conventional Commits, Jira footer, `Assisted-by:` trailer (2.1–2.3).
- §3: `gh pr create --base TC-9003`; post PR link on the Jira task (3.2, 3.3).
- §5: only the listed files; reuse existing client/hook patterns (5.1–5.8).

## Reuse Candidates
- `src/api/client.ts` — Axios instance with base URL and auth interceptors
- `src/api/rest.ts::fetchSboms` — pattern for a typed GET function
- `src/hooks/useSbomById.ts` — closest pattern: `useQuery` keyed by ID(s) with `enabled` guard
- `tests/mocks/handlers.ts` / `tests/mocks/fixtures/sboms.json` — existing MSW handler + fixture pattern

## Acceptance Criteria
- [ ] `SbomComparison` and item types in `src/api/models.ts` match the backend contract field-for-field
- [ ] `compareSboms(left, right)` issues `GET /api/v2/sbom/compare?left=...&right=...` via the shared Axios client
- [ ] `useSbomComparison(left, right)` does not fire a request unless both IDs are non-empty
- [ ] HTTP errors (400/404/500) surface as React Query errors, never as an empty comparison
- [ ] MSW handler and fixture are available for page tests

## Test Requirements
- [ ] Hook test: with both IDs, returns the fixture data
- [ ] Hook test: with one ID missing, no request is made
- [ ] Hook test: MSW returns 404 → hook reports `isError` and `data` is undefined (fail-closed)
- [ ] Hook test: query param names are exactly `left` and `right`

## Verification Commands
- `npx vitest run src/hooks/useSbomComparison.test.ts` — tests pass
- `npx tsc --noEmit` — no type errors

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9003 from main
- Depends on: Task 3 — Add GET /api/v2/sbom/compare endpoint (API contract; development can proceed against MSW mocks in parallel)
