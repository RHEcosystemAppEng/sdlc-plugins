<!-- Jira metadata: Summary="Add remediation module and GET /api/v2/remediation/summary endpoint" | Type=Task | Parent=EPIC-A (TC-9006: trustify-backend) | additional_fields={"labels":["ai-generated-jira"],"priority":{"name":"Major"},"fixVersions":[{"name":"RHTPA 1.5.0"}]} -->

## Repository
trustify-backend

## Target Branch
main

## Description
Create a new `remediation` domain module in `modules/fundamental` and implement `GET /api/v2/remediation/summary`, which returns portfolio-wide vulnerability remediation counts aggregated by severity (Critical/High/Medium/Low) × status (Open/In Progress/Resolved). This is the foundational backend endpoint for the TC-9006 remediation tracking dashboard (summary cards) and establishes the module skeleton that Tasks 2–4 extend. Aggregations must be computed from existing vulnerability/advisory and SBOM relationship data — no new database tables.

## Files to Modify
- `modules/fundamental/src/lib.rs` — declare the new `remediation` module
- `server/src/main.rs` — mount the remediation routes alongside existing modules

## Files to Create
- `modules/fundamental/src/remediation/mod.rs` — module root (`model`, `service`, `endpoints`)
- `modules/fundamental/src/remediation/model/mod.rs` — model module root
- `modules/fundamental/src/remediation/model/summary.rs` — `RemediationSummary`, `SeverityStatusCounts`, `RemediationStatus` enum
- `modules/fundamental/src/remediation/service/mod.rs` — `RemediationService` with `summary()` aggregation query
- `modules/fundamental/src/remediation/endpoints/mod.rs` — route registration for `/api/v2/remediation`
- `modules/fundamental/src/remediation/endpoints/summary.rs` — `GET /api/v2/remediation/summary` handler
- `tests/api/remediation.rs` — integration tests for remediation endpoints

## API Changes
- `GET /api/v2/remediation/summary` — NEW: returns
  `{ "total": u64, "by_status": { "open": u64, "in_progress": u64, "resolved": u64 }, "by_severity": [ { "severity": "critical"|"high"|"medium"|"low", "open": u64, "in_progress": u64, "resolved": u64 } ] }`.
  All four severities are always present (zero-filled).

## Implementation Notes
- Follow the existing domain module layout of `modules/fundamental/src/advisory/` (`model/summary.rs`, `service/advisory.rs`, `endpoints/mod.rs` + one file per handler such as `endpoints/list.rs`).
- Aggregate with a single grouped SeaORM query (`GROUP BY severity, status`) over `entity/src/sbom_advisory.rs` joined to `entity/src/advisory.rs`; take severity from the same source that populates `AdvisorySummary.severity` in `modules/fundamental/src/advisory/model/summary.rs`. Do not load rows into memory and count in Rust — the NFR requires p95 < 500ms with up to 10,000 tracked vulnerabilities.
- **Status source (open question):** confirm which existing field on `sbom_advisory` (or derivation from existing fields) represents Open / In Progress / Resolved. If none exists, stop and raise it on TC-9006 — adding a table violates the "no new database tables" NFR. Put the status mapping in one function on `RemediationService` so Tasks 2–4 reuse it.
- Zero-fill missing severity/status combinations in the service so the response shape is stable when there is no data (empty DB → all zeros, HTTP 200).
- Apply the `tower-http` caching middleware in the route builder the same way existing endpoint route builders configure it.
- Per CONVENTIONS.md §Module pattern: place model, service and endpoints in separate `model/`, `service/`, `endpoints/` submodules. Applies: task modifies `modules/fundamental/src/remediation/service/mod.rs` matching the convention's domain module (`modules/**/*.rs`) scope. Example: `modules/fundamental/src/advisory/`.
- Per CONVENTIONS.md §Error handling: handler returns `Result<Json<RemediationSummary>, AppError>` and wraps DB errors with `.context(...)`. Applies: task modifies `modules/fundamental/src/remediation/endpoints/summary.rs` matching the convention's Rust handler scope. Example: `modules/fundamental/src/advisory/endpoints/get.rs`.
- Per CONVENTIONS.md §Endpoint registration: register routes in `remediation/endpoints/mod.rs` and mount the module in `server/src/main.rs`. Applies: task modifies `server/src/main.rs` matching the convention's route registration scope. Example: `modules/fundamental/src/sbom/endpoints/mod.rs`.
- Per CONVENTIONS.md §Testing: integration tests hit the real PostgreSQL test DB and assert with `assert_eq!(resp.status(), StatusCode::OK)`. Applies: task modifies `tests/api/remediation.rs` matching the convention's `tests/api/*.rs` scope. Example: `tests/api/advisory.rs`.
- Constraints (docs/constraints.md): §1.4/§1.5 keep changes scoped to this task and inspect code before modifying; §2.1–2.3 Conventional Commits, `Implements <task-key>` footer, `Assisted-by:` trailer; §3.1–3.3 branch named after the task key, `gh pr create --base main`, post PR link on the Jira task; §5.1–5.4 only touch listed files, follow referenced patterns, reuse existing helpers.

## Reuse Candidates
- `common/src/error.rs::AppError` — standard handler error type
- `modules/fundamental/src/advisory/model/summary.rs::AdvisorySummary` — existing severity field/enum to reuse rather than redefining severity values
- `modules/fundamental/src/advisory/service/advisory.rs::AdvisoryService` — pattern for a fundamental-module service with DB access
- `entity/src/sbom_advisory.rs` — existing SBOM↔advisory correlation entity used as the aggregation source
- `common/src/db/query.rs` — shared query helpers

## Acceptance Criteria
- [ ] `GET /api/v2/remediation/summary` returns 200 with counts grouped by severity (Critical/High/Medium/Low) × status (Open/In Progress/Resolved)
- [ ] `by_status` totals equal the sum of the per-severity counts, and `total` equals the sum of `by_status`
- [ ] All four severities are present in `by_severity`, zero-filled when there is no data
- [ ] An empty database returns 200 with all counts 0 (not an error)
- [ ] No new database tables or migrations are introduced
- [ ] Routes are mounted in `server/src/main.rs` and served under `/api/v2/remediation`

## Test Requirements
- [ ] Integration test: seed SBOMs/advisories with mixed severities and statuses; assert exact counts per severity × status
- [ ] Integration test: empty database returns 200 with zero-filled response
- [ ] Integration test: totals consistency (`total` == sum of `by_status` == sum of `by_severity`)
- [ ] Unit test for the status mapping function in `RemediationService`

## Verification Commands
- `cargo test --test api remediation` — all remediation tests pass
- `curl -s localhost:8080/api/v2/remediation/summary | jq .by_severity` — four severity entries returned

## Documentation Updates
- `README.md` — add `/api/v2/remediation/summary` to the API endpoint list (full reference handled in Task 8)
