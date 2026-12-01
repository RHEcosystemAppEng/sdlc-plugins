<!-- Jira metadata: Summary="Add filterable GET /api/v2/remediation/vulnerabilities endpoint" | Type=Task | Parent=EPIC-A (TC-9006: trustify-backend) | additional_fields={"labels":["ai-generated-jira"],"priority":{"name":"Major"},"fixVersions":[{"name":"RHTPA 1.5.0"}]} -->

## Repository
trustify-backend

## Target Branch
main

## Description
Implement `GET /api/v2/remediation/vulnerabilities`, a paginated, filterable and sortable list of tracked vulnerabilities (advisory × product/SBOM with remediation status) that backs the TC-9006 dashboard's filterable vulnerability table (UC-1 step 4, UC-2 steps 2–4). Filters: severity, product, status. Sorting by severity must order Critical > High > Medium > Low.

## Files to Modify
- `modules/fundamental/src/remediation/model/mod.rs` — export the new model
- `modules/fundamental/src/remediation/service/mod.rs` — add `RemediationService::list_vulnerabilities()`
- `modules/fundamental/src/remediation/endpoints/mod.rs` — register the `/vulnerabilities` route
- `tests/api/remediation.rs` — add list/filter/sort tests

## Files to Create
- `modules/fundamental/src/remediation/model/item.rs` — `RemediationItem` struct and query parameter struct
- `modules/fundamental/src/remediation/endpoints/vulnerabilities.rs` — handler

## API Changes
- `GET /api/v2/remediation/vulnerabilities?severity={csv}&product={string}&status={csv}&sort={field[:asc|desc]}&offset={u64}&limit={u64}` — NEW: returns
  `PaginatedResults<{ "advisory_id": string, "identifier": string, "title": string, "severity": "critical"|"high"|"medium"|"low", "product": string, "sbom_id": string, "status": "open"|"in_progress"|"resolved" }>`.
  Invalid filter values return 400.

## Implementation Notes
- Build the query over `entity/src/sbom_advisory.rs` joined to `entity/src/advisory.rs` and `entity/src/sbom.rs`; apply all filters and pagination in SQL via `common/src/db/query.rs` so the endpoint scales to 10,000 tracked vulnerabilities.
- Reuse the status mapping from Task 1 and the product derivation from Task 2 (`RemediationService`) — do not re-implement.
- Severity sort must use a severity rank (CASE expression) rather than lexical order.
- Reject unknown `severity`/`status` values with `AppError` (400) instead of silently returning an empty list.
- Per CONVENTIONS.md §Response types: return `PaginatedResults<RemediationItem>`. Applies: task modifies `modules/fundamental/src/remediation/endpoints/vulnerabilities.rs` matching the convention's Rust list endpoint scope. Example: `modules/fundamental/src/advisory/endpoints/list.rs`.
- Per CONVENTIONS.md §Query helpers: use shared filtering, pagination and sorting. Applies: task modifies `modules/fundamental/src/remediation/service/mod.rs` matching the convention's Rust service/query scope. Example: `modules/fundamental/src/advisory/service/advisory.rs`.
- Per CONVENTIONS.md §Error handling: `Result<T, AppError>` with `.context()`. Applies: task modifies `modules/fundamental/src/remediation/endpoints/vulnerabilities.rs` matching the convention's Rust handler scope.
- Per CONVENTIONS.md §Testing: integration tests with `assert_eq!(resp.status(), StatusCode::OK)`. Applies: task modifies `tests/api/remediation.rs` matching the convention's `tests/api/*.rs` scope. Example: `tests/api/advisory.rs`.
- Constraints (docs/constraints.md): §1.4/§1.5; §2.1–2.3; §3.1–3.3 (`--base main`); §5.1–5.4.

## Reuse Candidates
- `modules/fundamental/src/advisory/endpoints/list.rs` — existing filtered/paginated advisory list handler
- `modules/fundamental/src/advisory/service/advisory.rs::AdvisoryService` — list/search query patterns
- `common/src/db/query.rs` — filtering/pagination/sorting helpers
- `common/src/model/paginated.rs::PaginatedResults`

## Acceptance Criteria
- [ ] Endpoint returns 200 with paginated `items` and `total`
- [ ] `severity`, `product`, `status` filters work individually and combined
- [ ] `sort=severity:desc` orders Critical, High, Medium, Low
- [ ] Unknown filter values return 400
- [ ] Filtering and pagination execute in the database (no in-memory filtering)

## Test Requirements
- [ ] Integration test per filter (severity, product, status) and a combined-filter test
- [ ] Integration test for severity sort order
- [ ] Integration test for pagination `total`
- [ ] Integration test for 400 on invalid filter value

## Verification Commands
- `cargo test --test api remediation` — all remediation tests pass

## Documentation Updates
- `README.md` — add `/api/v2/remediation/vulnerabilities` to the API endpoint list

## Dependencies
- Depends on: Task 1 — Add remediation module and GET /api/v2/remediation/summary endpoint
