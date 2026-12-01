## Repository
trustify-backend

## Target Branch
main

## Description
Expose the license compliance report via `GET /api/v2/sbom/{id}/license-report` for TC-9004. The endpoint calls `SbomService::license_report` (Task 2) with the configured `LicensePolicy` (Task 1) and returns `{ groups: [{ license, packages, compliant }] }`. This supports UC-1 (compliance officer reviews flagged licenses) and UC-2 (CI pipeline fails the build when any group has `compliant: false`).

## Files to Modify
- `modules/fundamental/src/sbom/endpoints/mod.rs` — register the `/api/v2/sbom/{id}/license-report` route alongside the existing `list` and `get` routes
- `server/src/main.rs` — load the `LicensePolicy` at startup (configurable path, default `license-policy.json`) and make it available to the sbom endpoints (state/extension); fail startup if the policy cannot be loaded
- `tests/api/sbom.rs` — add integration tests for the new endpoint

## Files to Create
- `modules/fundamental/src/sbom/endpoints/license_report.rs` — Axum handler for `GET /api/v2/sbom/{id}/license-report`

## API Changes
- `GET /api/v2/sbom/{id}/license-report` — NEW: returns `LicenseReport` `{ groups: [{ license: string, packages: PackageSummary[], compliant: boolean }] }`; 404 when the SBOM does not exist

## Implementation Notes
- Mirror the handler shape of `modules/fundamental/src/sbom/endpoints/get.rs` (`GET /api/v2/sbom/{id}`): path extraction of `id`, call into `SbomService`, return `Result<Json<LicenseReport>, AppError>`.
- The response is a single report object, not a list — do not wrap it in `PaginatedResults<T>` (`common/src/model/paginated.rs` is for list endpoints only).
- Route registration follows the existing pattern in `modules/fundamental/src/sbom/endpoints/mod.rs`; `server/src/main.rs` already mounts the sbom module, so only the policy state wiring is added there.
- Caching: the project uses `tower-http` caching middleware configured in route builders. Since the report depends on both SBOM data and the policy file, either disable caching for this route or keep cache TTL consistent with the `get` route — document the choice in the handler.
- Fail closed: if the policy is not available at request time the handler must return an error status (5xx), never a 200 with all groups `compliant: true`. Startup in `server/src/main.rs` must abort with a clear error when the configured policy file is missing or invalid.
- The endpoint uses the same authentication/authorization as the other `/api/v2/sbom` routes; do not add any unauthenticated, debug, or administrative routes as part of this task.
- Per CONVENTIONS.md §Endpoint registration: each module's `endpoints/mod.rs` registers its routes and `server/main.rs` mounts the module.
  Applies: task modifies modules/fundamental/src/sbom/endpoints/mod.rs matching the convention's endpoint registration scope.
  Reference: `modules/fundamental/src/sbom/endpoints/mod.rs` (existing `list`/`get` registration).
- Per CONVENTIONS.md §Error handling: the handler returns `Result<T, AppError>` with `.context()` wrapping.
  Applies: task creates modules/fundamental/src/sbom/endpoints/license_report.rs matching the convention's Rust handler `.rs` scope.
  Reference: `modules/fundamental/src/sbom/endpoints/get.rs`.
- Per CONVENTIONS.md §Testing: integration tests live in `tests/api/`, hit a real PostgreSQL test database, and assert status with `assert_eq!(resp.status(), StatusCode::OK)`.
  Applies: task modifies tests/api/sbom.rs matching the convention's `tests/api/` integration test scope.
  Reference: `tests/api/sbom.rs`.
- Per CONVENTIONS.md §Caching: cache configuration lives in the endpoint route builders.
  Applies: task modifies modules/fundamental/src/sbom/endpoints/mod.rs matching the convention's endpoint route builder scope.
- Constraints (docs/constraints.md): Conventional Commits with Jira footer and `Assisted-by:` trailer (§2.1–2.3); PR with `--base main`, link posted on the Jira task (§3.2, §3.3); stay within listed files, inspect before modifying, reuse rather than duplicate, parity with sibling endpoints on error handling/caching/auth (§5.1–5.4, §5.8); scope limited to this task (§1.4, §1.5).

## Reuse Candidates
- `modules/fundamental/src/sbom/endpoints/get.rs` — sibling handler for `GET /api/v2/sbom/{id}`; copy its extraction, error mapping, and caching pattern
- `modules/fundamental/src/sbom/endpoints/mod.rs` — route registration pattern
- `tests/api/sbom.rs` — existing SBOM integration test setup/fixtures (ingest an SBOM, then call the endpoint)

## Acceptance Criteria
- [ ] `GET /api/v2/sbom/{id}/license-report` returns 200 with `{ groups: [{ license, packages, compliant }] }` for an ingested SBOM
- [ ] Non-compliant licenses (per `license-policy.json`) are returned with `compliant: false`
- [ ] Transitive dependency packages appear in the response
- [ ] Unknown SBOM ID returns 404
- [ ] Server refuses to start (clear error) when the configured policy file is missing or malformed — no silent permissive default
- [ ] The route is registered in `modules/fundamental/src/sbom/endpoints/mod.rs` and uses the same auth as sibling `/api/v2/sbom` routes
- [ ] p95 response time < 500ms for an SBOM with 1000 packages

## Test Requirements
- [ ] Integration test: ingest SBOM with MIT and GPL-3.0-only packages; assert 200 and that the GPL group has `compliant: false` and the MIT group `compliant: true`
- [ ] Integration test: transitive dependency licenses included in response
- [ ] Integration test: unknown SBOM ID returns `StatusCode::NOT_FOUND`
- [ ] Integration test (fail-closed): package without license data yields a `compliant: false` group, so a CI gate checking for `compliant: false` fails
- [ ] Test (fail-closed): server/policy initialization with a missing policy path returns an error
- [ ] Performance test or benchmark: 1000-package SBOM report completes within the p95 < 500ms budget

## Verification Commands
- `cargo test -p tests --test api sbom` — SBOM integration tests including license-report pass
- `curl -s http://localhost:8080/api/v2/sbom/<id>/license-report | jq '.groups[] | select(.compliant == false)'` — lists non-compliant groups

## Documentation Updates
- `README.md` — mention the new endpoint and the `license-policy.json` configuration option (detailed docs are covered by Task 4)

## Dependencies
- Depends on: Task 1 — Add configurable license compliance policy
- Depends on: Task 2 — Implement license report aggregation service
