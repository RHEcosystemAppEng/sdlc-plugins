# Task 3 — Add filter parameters to the search endpoint

**Summary:** TC-9002: Add entity-type, severity, and license filters to /api/v2/search
**Labels:** ai-generated-jira
**Priority:** Normal (inherited from TC-9002)
**Fix Versions:** RHTPA 1.6.0 (inherited from TC-9002, fixVersion scope = both)

## Repository
trustify-backend

## Target Branch
main

## Description
Addresses the TC-9002 MVP requirement "Add filters" ("Some kind of filtering capability"). The Feature does not specify which fields should be filterable, so this task proposes a minimal filter set grounded in fields that already exist on the search entity models:

- `type` — restrict results to one or more entity types (`sbom`, `advisory`, `package`)
- `severity` — filter advisory results by the `severity` field on `AdvisorySummary`
- `license` — filter package results by the `license` field on `PackageSummary`

**Assumption (pending clarification, see impact map Open Questions Q4):** these three filters are the intended "filtering capability". If product defines a different filter set (e.g., date ranges, SBOM name/version, CPE), this task must be updated before implementation. All filters are optional query parameters, so the change is backward-compatible.

## Files to Modify
- `modules/search/src/endpoints/mod.rs` — accept optional `type`, `severity`, and `license` query parameters and pass them to the service
- `modules/search/src/service/mod.rs` — apply the filters to the search query using the shared query helpers
- `tests/api/search.rs` — add filter integration tests

## API Changes
- `GET /api/v2/search` — MODIFY: adds optional query parameters `type` (comma-separated: `sbom`, `advisory`, `package`), `severity` (advisory severity value), and `license` (package license identifier). Omitting all filters preserves current behavior. Invalid filter values return `400 Bad Request`.

## Implementation Notes
- Use the shared filtering helpers in `common/src/db/query.rs` to build filter conditions — do not write bespoke WHERE-clause construction in `SearchService`.
- Severity values: read the `severity` field definition on `AdvisorySummary` in `modules/fundamental/src/advisory/model/summary.rs` (and `entity/src/advisory.rs`) to determine the valid value set; validate against it.
- License values: see the `license` field on `PackageSummary` in `modules/fundamental/src/package/model/summary.rs` and the `entity/src/package_license.rs` mapping; filtering by license requires joining through `package_license`.
- Semantics: `severity` applies only to advisory results and `license` only to package results. When `severity` is supplied without `type`, other entity types are excluded (a severity filter implies advisories). Document this in the endpoint doc comment.
- Unknown `type` or `severity` values must return `400` via `AppError` rather than silently returning an empty list.
- Per CONVENTIONS.md §Query Helpers: shared filtering, pagination, and sorting go through `common/src/db/query.rs`.
  Applies: task modifies `modules/search/src/service/mod.rs` matching the convention's query-building scope.
- Per CONVENTIONS.md §Error Handling: return `Result<T, AppError>` with `.context()` wrapping; map invalid filter input to a bad-request `AppError` variant in `common/src/error.rs`.
  Applies: task modifies `modules/search/src/endpoints/mod.rs` matching the convention's handler scope.
- Per CONVENTIONS.md §Testing: integration tests in `tests/api/` against the PostgreSQL test database, `assert_eq!(resp.status(), StatusCode::OK)` pattern.
  Applies: task modifies `tests/api/search.rs` matching the convention's integration test scope. Example: `tests/api/advisory.rs`.
- Check `modules/fundamental/src/advisory/endpoints/list.rs` and `modules/fundamental/src/package/endpoints/list.rs` for existing filter query-parameter handling and mirror the parameter naming for consistency.
- Constraints (docs/constraints.md): §2.1–2.3 commit rules, §3.1/§3.3 PR rules (`--base main`), §5.1–5.4 code change rules.

## Reuse Candidates
- `common/src/db/query.rs` — shared filter builder helpers
- `modules/fundamental/src/advisory/endpoints/list.rs` — existing advisory list endpoint; reuse its filter parameter parsing pattern if present
- `modules/fundamental/src/package/endpoints/list.rs` — existing package list endpoint; reuse its filter parameter parsing pattern if present
- `common/src/error.rs::AppError` — error type for invalid filter input

## Acceptance Criteria
- [ ] `GET /api/v2/search?q=<term>&type=advisory` returns only advisory results
- [ ] `GET /api/v2/search?q=<term>&type=sbom,package` returns only SBOM and package results
- [ ] `GET /api/v2/search?q=<term>&severity=<value>` returns only advisories with that severity
- [ ] `GET /api/v2/search?q=<term>&license=<id>` returns only packages with that license
- [ ] Filters combine with AND semantics and work together with relevance ordering and pagination
- [ ] Invalid `type` or `severity` values return `400 Bad Request` (not an empty 200)
- [ ] Requests without filter parameters behave exactly as before

## Test Requirements
- [ ] Integration test per filter (`type`, `severity`, `license`) asserting only matching entities are returned
- [ ] Integration test combining `type` + `severity` filters
- [ ] Integration test asserting `400` for an invalid `type` and an invalid `severity`
- [ ] Integration test asserting the unfiltered response is unchanged
- [ ] Existing `tests/api/search.rs` tests pass

## Verification Commands
- `cargo test --manifest-path tests/Cargo.toml search` — all search integration tests pass

## Documentation Updates
- `README.md` — document the new `type`, `severity`, and `license` query parameters on `/api/v2/search` (if the README documents API endpoints)

## Dependencies
- Depends on: Task 2 — Rank search results by relevance (both tasks modify `modules/search/src/service/mod.rs` and `tests/api/search.rs`; sequence to avoid merge conflicts)
