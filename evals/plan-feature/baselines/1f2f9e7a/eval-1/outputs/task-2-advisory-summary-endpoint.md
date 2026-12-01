# Task 2 — Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache

**Summary**: TC-9001: Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache
**Labels**: ai-generated-jira | **Priority**: Major | **Fix Versions**: RHTPA 1.5.0

## Repository
trustify-backend

## Target Branch
main

## Description
Expose the severity aggregation from Task 1 as a REST endpoint, `GET /api/v2/sbom/{id}/advisory-summary`. A single call returns `{ critical, high, medium, low, total }` for an SBOM, replacing multi-page advisory fetching in dashboards (TC-9001, UC-1). The endpoint returns 404 for unknown SBOM IDs, consistent with existing SBOM endpoints. Responses are cached for 5 minutes using the existing caching infrastructure.

## Files to Modify
- `modules/fundamental/src/sbom/endpoints/mod.rs` — register the `/api/v2/sbom/{id}/advisory-summary` route and attach a 5-minute cache layer to it

## Files to Create
- `modules/fundamental/src/sbom/endpoints/advisory_summary.rs` — GET handler that calls `SbomService::advisory_severity_summary` and returns JSON

## API Changes
- `GET /api/v2/sbom/{id}/advisory-summary` — NEW: returns `200 { "critical": N, "high": N, "medium": N, "low": N, "total": N }` (unique advisories); `404` if the SBOM does not exist; response cached for 300 seconds

## Implementation Notes
- Model the handler on `modules/fundamental/src/sbom/endpoints/get.rs` (`GET /api/v2/sbom/{id}`): same path-parameter extraction, same `SbomService` state injection, and the same 404 behaviour through `AppError` (`common/src/error.rs`).
- Response type is the single object `AdvisorySeveritySummary` from Task 1 (`modules/fundamental/src/sbom/model/advisory_summary.rs`), **not** `PaginatedResults<T>`, because this is not a list endpoint.
- Caching: per the repository, caching uses `tower-http` caching middleware configured in endpoint route builders. Apply a cache layer with a 300-second TTL to this route only, in `sbom/endpoints/mod.rs`. Key the cache by request path so each SBOM ID gets its own entry. Expose the cache handle/key format (for example a `advisory_summary_cache_key(sbom_id)` helper) so Task 4 can invalidate entries. Do not cache 404 responses, so an SBOM ingested after a 404 is visible right away.
- `server/src/main.rs` already mounts the sbom module routes, so no change is needed there. Verify this during implementation.
- Per CONVENTIONS.md §Endpoint registration: register the new route in the module's `endpoints/mod.rs` next to the existing `list.rs`/`get.rs` routes. Applies: task modifies `modules/fundamental/src/sbom/endpoints/mod.rs` matching the convention's Rust endpoint-registration (`endpoints/mod.rs`) scope.
- Per CONVENTIONS.md §Caching: configure the 5-minute cache in the endpoint route builder using the existing `tower-http` caching middleware. Do not add a new caching dependency. Applies: task modifies `modules/fundamental/src/sbom/endpoints/mod.rs` matching the convention's Rust endpoint route builder scope.
- Per CONVENTIONS.md §Error handling: the handler returns `Result<Json<AdvisorySeveritySummary>, AppError>` with `.context()` wrapping. Applies: task creates `modules/fundamental/src/sbom/endpoints/advisory_summary.rs` matching the convention's Rust handler (`.rs`) scope.
- Per CONVENTIONS.md §Testing: integration tests go in `tests/api/sbom.rs` and use the `assert_eq!(resp.status(), StatusCode::OK)` pattern. Applies: task creates `modules/fundamental/src/sbom/endpoints/advisory_summary.rs` matching the convention's Rust (`.rs`) backend code scope.
- If the sbom endpoints carry OpenAPI annotations (utoipa), annotate the new handler the same way.
- Constraints (docs/constraints.md):
  - §2: Conventional Commits, Jira ID in the footer, `Assisted-by:` trailer.
  - §3: `gh pr create --base main`, and the PR link is posted to the Jira task.
  - §5: stay within the listed files, inspect before modifying, no duplicated logic, and keep parity with sibling handlers (`get.rs`) on error handling and logging.

## Reuse Candidates
- `modules/fundamental/src/sbom/endpoints/get.rs` — handler pattern for `/api/v2/sbom/{id}`, including 404 handling
- `modules/fundamental/src/sbom/endpoints/mod.rs` — existing route registration and any existing cache layer configuration
- `common/src/error.rs::AppError` — `IntoResponse` maps not-found to 404

## Acceptance Criteria
- [ ] `GET /api/v2/sbom/{id}/advisory-summary` returns 200 with `{ critical, high, medium, low, total }` for an existing SBOM
- [ ] Counts reflect unique advisories (deduplicated by advisory ID)
- [ ] Returns 404 for a non-existent SBOM ID, with the same error body shape as `GET /api/v2/sbom/{id}`
- [ ] Successful responses are cached for 5 minutes (repeat requests within the TTL do not re-run the aggregation query; response cache headers reflect a 300s max-age if the middleware sets them)
- [ ] 404 responses are not cached
- [ ] The cache key or handle for an SBOM's summary is reachable from the ingestor module (for Task 4)
- [ ] Existing `/api/v2/sbom` and `/api/v2/sbom/{id}` behaviour is unchanged

## Test Requirements
- [ ] Integration test in `tests/api/sbom.rs`: 200 with correct JSON shape and counts for a seeded SBOM
- [ ] Integration test: 404 for a random UUID / unknown ID
- [ ] Integration test: second request within the TTL is served from cache (for example by adding an advisory link directly in the DB between calls, without invalidation, and asserting the counts are unchanged)
- [ ] Integration test: existing SBOM endpoint tests still pass

## Verification Commands
- `cargo test --test api sbom` — all SBOM endpoint tests pass
- `curl -s localhost:8080/api/v2/sbom/<id>/advisory-summary` — returns JSON with the five count fields (with the server running against seeded data)

## Documentation Updates
- `README.md` — if it lists API endpoints, add `GET /api/v2/sbom/{id}/advisory-summary`. The full API reference update is covered by Task 5.

## Dependencies
- Depends on: Task 1 — Add advisory severity aggregation model and SbomService method
