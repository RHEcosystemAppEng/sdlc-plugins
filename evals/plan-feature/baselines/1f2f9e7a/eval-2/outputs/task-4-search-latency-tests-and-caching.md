# Task 4 — Add search response caching and a latency regression test

**Summary:** TC-9002: Cache /api/v2/search responses and add latency regression test
**Labels:** ai-generated-jira
**Priority:** Normal (inherited from TC-9002)
**Fix Versions:** RHTPA 1.6.0 (inherited from TC-9002, fixVersion scope = both)

## Repository
trustify-backend

## Target Branch
main

## Description
Second part of the TC-9002 MVP requirement "Search should be faster" and the NFR "Should be fast enough". The Feature gives no numeric target, so this task (a) adds a latency regression test that makes "fast enough" measurable and (b) applies the project's standard `tower-http` caching middleware to the search route so repeated identical queries are served without re-querying the database.

**Assumption (pending clarification, see impact map Open Questions Q2):** the provisional latency target is p95 < 500 ms for `GET /api/v2/search?q=<term>` on the integration test dataset. Product/engineering must confirm or replace this number; the test threshold is a single constant so it can be changed without restructuring the test.

## Files to Modify
- `modules/search/src/endpoints/mod.rs` — add `tower-http` caching configuration to the search route builder
- `tests/api/search.rs` — add a latency regression test and a cache-header test

## Implementation Notes
- Per CONVENTIONS.md §Caching: the project uses `tower-http` caching middleware configured in endpoint route builders. Configure caching for `/api/v2/search` in `modules/search/src/endpoints/mod.rs`, mirroring how other modules configure it (e.g., `modules/fundamental/src/sbom/endpoints/mod.rs` or `modules/fundamental/src/advisory/endpoints/mod.rs`).
  Applies: task modifies `modules/search/src/endpoints/mod.rs` matching the convention's endpoint route builder scope.
- Per CONVENTIONS.md §Testing: integration tests in `tests/api/` hit a real PostgreSQL test database; use `assert_eq!(resp.status(), StatusCode::OK)`.
  Applies: task modifies `tests/api/search.rs` matching the convention's integration test scope.
- Cache key must include the full query string (`q`, filters from Task 3, pagination, sort) so different queries never share a cached response.
- Use a short max-age (e.g., 60 s) because newly ingested SBOMs/advisories (via `modules/ingestor`) must appear in search reasonably quickly; document the chosen value and its staleness trade-off in the route builder comment.
- Latency test: issue N (e.g., 20) warm requests against the seeded test DB, compute p95, and assert it is below a named constant (`SEARCH_P95_BUDGET_MS`). Keep the test deterministic enough for CI (warm-up request first; tolerate CI variance via the budget, not retries).
- Do not modify `server/src/main.rs` — route mounting is unchanged.
- Constraints (docs/constraints.md): §2.1–2.3 commit rules, §3.1/§3.3 PR rules (`--base main`), §5.1–5.4 code change rules.

## Reuse Candidates
- Existing `tower-http` caching configuration in other modules' `endpoints/mod.rs` route builders — copy the established configuration rather than introducing a new caching approach

## Acceptance Criteria
- [ ] `GET /api/v2/search` responses carry the cache headers produced by the project's standard `tower-http` caching configuration
- [ ] Requests differing in any query parameter are not served each other's cached responses
- [ ] A latency regression test asserts p95 of `GET /api/v2/search` is below `SEARCH_P95_BUDGET_MS` (provisionally 500 ms, pending confirmation)
- [ ] Existing search tests pass

## Test Requirements
- [ ] Integration test asserting cache headers are present on a search response
- [ ] Integration test asserting two different `q` values return different bodies (no cache collision)
- [ ] Latency regression test as described in Implementation Notes

## Verification Commands
- `cargo test --manifest-path tests/Cargo.toml search` — all search integration tests, including the latency test, pass

## Dependencies
- Depends on: Task 1 — Add full-text search indexes for searchable entities (latency budget assumes indexes are in place)
- Depends on: Task 3 — Add filter parameters to the search endpoint (cache key must cover filter parameters; both tasks modify `modules/search/src/endpoints/mod.rs`)
