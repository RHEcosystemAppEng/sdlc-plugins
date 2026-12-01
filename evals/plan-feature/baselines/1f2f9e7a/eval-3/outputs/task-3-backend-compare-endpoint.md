# Task 3 — Add GET /api/v2/sbom/compare endpoint

**Summary:** TC-9003: Add GET /api/v2/sbom/compare endpoint with integration tests
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Critical (inherited from TC-9003)
**Fix Versions:** RHTPA 1.5.0 (inherited from TC-9003)
**Parent:** none (no Epic-level type discovered)

---

## Repository
trustify-backend

## Target Branch
TC-9003

## Description
Expose the SBOM diff computed by `SbomService::compare` (Task 2) as a new REST endpoint `GET /api/v2/sbom/compare?left={id1}&right={id2}`. This is the endpoint the new frontend comparison page (TC-9003) calls, and it must load directly from a shared URL (UC-2), so it takes both IDs as query parameters.

## Files to Modify
- `modules/fundamental/src/sbom/endpoints/mod.rs` — register the `/api/v2/sbom/compare` route alongside the existing list/get routes
- `tests/api/sbom.rs` — add integration tests for the compare endpoint

## Files to Create
- `modules/fundamental/src/sbom/endpoints/compare.rs` — Axum handler: parse `left`/`right` query params, call `SbomService::compare`, return `Json<SbomComparison>`

## API Changes
- `GET /api/v2/sbom/compare?left={id1}&right={id2}` — NEW: returns `SbomComparison` (`added_packages`, `removed_packages`, `version_changes`, `new_vulnerabilities`, `resolved_vulnerabilities`, `license_changes`). 200 on success; 400 when `left` or `right` is missing/malformed; 404 when either SBOM does not exist.

## Implementation Notes
- Follow the handler shape of `modules/fundamental/src/sbom/endpoints/get.rs` (single-resource GET returning `Result<Json<T>, AppError>`), but take a `Query<CompareParams { left, right }>` extractor instead of a path param.
- **Route ordering:** `compare` is a static segment under `/api/v2/sbom` next to the existing `/api/v2/sbom/{id}` route in `endpoints/mod.rs`. Register it so `compare` is never captured as an `{id}` (Axum's router prioritises static segments, but add an integration test that proves `GET /api/v2/sbom/compare?...` does not hit the `get` handler).
- **Fail-closed:** missing `left`/`right` → 400 (do not default to an empty diff); unknown ID → 404 propagated from the service's `AppError`. An empty 200 response must only ever mean "the SBOMs have no differences".
- **Caching:** SBOM contents are immutable after ingestion, so the compare response is cacheable; configure caching in the route builder the same way the existing sbom routes do.
- **Performance / supportability:** the feature requires p95 < 1s for 2000 packages per SBOM and monitoring for timeouts. Add a `tracing` span on the handler (matching sibling handlers) so the endpoint shows up in existing latency instrumentation. (Adding the panel to the Grafana dashboard is out of scope — see impact map "Excluded requirements".)
- If the existing endpoints register OpenAPI paths via `utoipa`, add `#[utoipa::path(...)]` for the new handler so the generated API client/spec includes it.

Per CONVENTIONS.md §Endpoint registration: register the route in the sbom module's `endpoints/mod.rs`; `server/src/main.rs` already mounts the sbom module so it should need no change (verify at implementation time).
Applies: task modifies `modules/fundamental/src/sbom/endpoints/mod.rs` matching the convention's `endpoints/mod.rs` route-registration scope.

Per CONVENTIONS.md §Error handling: the handler returns `Result<Json<SbomComparison>, AppError>` and wraps fallible calls with `.context()`.
Applies: task creates `modules/fundamental/src/sbom/endpoints/compare.rs` matching the convention's Rust (`.rs`) handler scope.

Per CONVENTIONS.md §Caching: configure `tower-http` caching in the endpoint route builder, mirroring the existing `/api/v2/sbom/{id}` route.
Applies: task modifies `modules/fundamental/src/sbom/endpoints/mod.rs` matching the convention's endpoint route-builder scope.

Per CONVENTIONS.md §Testing: add integration tests in `tests/api/sbom.rs` against the real PostgreSQL test database using the `assert_eq!(resp.status(), StatusCode::OK)` pattern.
Applies: task modifies `tests/api/sbom.rs` matching the convention's `tests/api/` integration test scope.

**Project constraints (docs/constraints.md):**
- §1 Skill scope: scope changes to this task; inspect before modifying (1.4, 1.5).
- §2 Commits: Conventional Commits, Jira footer, `Assisted-by:` trailer (2.1–2.3).
- §3 PRs: `gh pr create --base TC-9003`; post PR link on the Jira task (3.2, 3.3).
- §5 Code changes: only listed files; follow `get.rs` pattern; check parity with sibling handlers on error handling, logging, caching (5.1–5.8).

## Reuse Candidates
- `modules/fundamental/src/sbom/endpoints/get.rs` — closest sibling handler (single GET returning a details struct)
- `modules/fundamental/src/sbom/endpoints/list.rs` — example of query-parameter extraction in this module
- `common/src/error.rs::AppError` — 400/404 mapping via `IntoResponse`
- `tests/api/sbom.rs` — existing SBOM integration-test setup (ingesting fixture SBOMs, test client)

## Acceptance Criteria
- [ ] `GET /api/v2/sbom/compare?left={id1}&right={id2}` returns 200 with the `SbomComparison` JSON shape
- [ ] Missing `left` or `right` returns 400, not an empty diff
- [ ] Unknown `left` or `right` ID returns 404, not an empty diff
- [ ] Existing `GET /api/v2/sbom` and `GET /api/v2/sbom/{id}` behaviour is unchanged
- [ ] Response time p95 < 1s for two SBOMs of ~2000 packages each (measured locally against the test DB)

## Test Requirements
- [ ] Integration test: ingest two fixture SBOMs differing by known packages/versions/licenses/advisories; assert each of the six arrays contains exactly the expected entries
- [ ] Integration test: comparing an SBOM with itself returns 200 and six empty arrays
- [ ] Integration test: missing `right` param returns 400
- [ ] Integration test: non-existent SBOM ID returns 404 (fail-closed — asserts the body is not an empty diff)
- [ ] Integration test: `GET /api/v2/sbom/{id}` still returns the SBOM details (route not shadowed)
- [ ] Integration test or benchmark: ~2000-package SBOM pair completes under 1s

## Verification Commands
- `cargo test -p tests sbom` — SBOM integration tests pass
- `curl -s "http://localhost:8080/api/v2/sbom/compare?left=<id1>&right=<id2>" | jq 'keys'` — prints the six diff keys

## Documentation Updates
- `README.md` — add the new `GET /api/v2/sbom/compare` endpoint to any endpoint list/API overview present

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9003 from main
- Depends on: Task 2 — Add SBOM comparison diff model and SbomService::compare
