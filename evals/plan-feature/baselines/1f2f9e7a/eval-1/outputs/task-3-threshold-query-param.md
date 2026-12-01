# Task 3 — Support optional threshold query parameter on advisory-summary (non-MVP)

**Summary**: TC-9001: Support optional ?threshold query parameter on advisory-summary endpoint
**Labels**: ai-generated-jira | **Priority**: Major | **Fix Versions**: RHTPA 1.5.0

## Repository
trustify-backend

## Target Branch
main

## Description
Add an optional `threshold` query parameter to `GET /api/v2/sbom/{id}/advisory-summary` so alerting integrations can request only counts at or above a severity level (TC-9001 UC-2, e.g. `?threshold=critical`). This requirement is marked **non-MVP** in the Feature and can be scheduled after the MVP tasks.

Interpretation decided during planning, because the Feature wording is ambiguous ("filter counts above a severity" vs. "only critical count is returned"): `threshold=<level>` returns only the severity buckets **at or above** that level, and `total` is their sum. For example, `threshold=critical` returns `{ critical: N, total: N }` and `threshold=high` returns `{ critical, high, total }`. Without the parameter, the response is unchanged.

## Files to Modify
- `modules/fundamental/src/sbom/endpoints/advisory_summary.rs` — parse an optional `threshold` query parameter and validate it
- `modules/fundamental/src/sbom/model/advisory_summary.rs` — make bucket fields optional in serialization (`#[serde(skip_serializing_if = "Option::is_none")]`) so filtered responses omit buckets below the threshold
- `modules/fundamental/src/sbom/service/sbom.rs` — accept an optional minimum severity and filter the buckets/total accordingly

## API Changes
- `GET /api/v2/sbom/{id}/advisory-summary?threshold={critical|high|medium|low}` — MODIFY: optional query param. When present, only buckets at or above the threshold are returned and `total` is their sum. Invalid values return 400. When absent, the response is identical to Task 2.

## Implementation Notes
- Parse the parameter with Axum `Query<...>` extraction, following how `modules/fundamental/src/advisory/endpoints/list.rs` / `sbom/endpoints/list.rs` extract query parameters.
- Validate against the severity type reused from `modules/fundamental/src/advisory/model/summary.rs::AdvisorySummary` (case-insensitive). Unknown values map to a bad-request `AppError` variant (`common/src/error.rs`), giving 400 rather than silently ignoring the parameter.
- Caching (Task 2): the cache key must include the query string, so `?threshold=critical` and the unfiltered response are cached separately. Task 4's invalidation must clear all variants for an SBOM (invalidate by SBOM-ID prefix).
- Per CONVENTIONS.md §Error handling: return `AppError` for invalid input with `.context()`. Applies: task modifies `modules/fundamental/src/sbom/endpoints/advisory_summary.rs` matching the convention's Rust handler (`.rs`) scope.
- Per CONVENTIONS.md §Query helpers: use `common/src/db/query.rs` filtering helpers if filtering is pushed into SQL. Applies: task modifies `modules/fundamental/src/sbom/service/sbom.rs` matching the convention's Rust service/query (`.rs`) scope.
- Per CONVENTIONS.md §Testing: tests go in `tests/api/sbom.rs` against the real PostgreSQL test DB. Applies: task modifies `modules/fundamental/src/sbom/endpoints/advisory_summary.rs` matching the convention's Rust (`.rs`) backend code scope.
- Constraints (docs/constraints.md):
  - §2: Conventional Commits, Jira ID in the footer, `Assisted-by:` trailer.
  - §3: `--base main`, and the PR link is posted to Jira.
  - §5: scoped changes, inspect before modifying, reuse the existing severity type.

## Reuse Candidates
- `modules/fundamental/src/advisory/model/summary.rs::AdvisorySummary` — severity type for parsing and ordering
- `modules/fundamental/src/sbom/endpoints/list.rs` — existing query-parameter extraction pattern
- `common/src/db/query.rs` — shared filtering helpers

## Acceptance Criteria
- [ ] `?threshold=critical` returns only `critical` and `total` (total = critical)
- [ ] `?threshold=high` returns `critical`, `high`, and `total` (sum of both)
- [ ] `?threshold=medium` and `?threshold=low` behave analogously
- [ ] Threshold matching is case-insensitive (`Critical` == `critical`)
- [ ] An invalid threshold value returns 400 (not a silent unfiltered response)
- [ ] Without `threshold`, the response is identical to the Task 2 behaviour
- [ ] Filtered and unfiltered responses are cached under distinct keys
- [ ] 404 is still returned for unknown SBOM IDs regardless of `threshold`

## Test Requirements
- [ ] Integration test in `tests/api/sbom.rs` for each threshold level, asserting returned fields and total
- [ ] Integration test: invalid threshold returns 400
- [ ] Integration test: no threshold returns all five fields (regression)
- [ ] Integration test: unknown SBOM with threshold returns 404

## Verification Commands
- `cargo test --test api sbom` — threshold tests pass

## Dependencies
- Depends on: Task 2 — Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache
