<!-- Jira metadata: Summary="Add GET /api/v2/remediation/trend endpoint" | Type=Task | Parent=EPIC-A (TC-9006: trustify-backend) | additional_fields={"labels":["ai-generated-jira"],"priority":{"name":"Major"},"fixVersions":[{"name":"RHTPA 1.5.0"}]} -->

## Repository
trustify-backend

## Target Branch
main

## Description
Implement `GET /api/v2/remediation/trend`, returning daily remediation status counts over the past N days (default 30) to drive the TC-9006 dashboard progress chart (UC-1 step 3). Computed from existing timestamps on correlation/advisory data — no snapshot or history table may be added.

## Files to Modify
- `modules/fundamental/src/remediation/model/mod.rs` — export the new model
- `modules/fundamental/src/remediation/service/mod.rs` — add `RemediationService::trend(days)`
- `modules/fundamental/src/remediation/endpoints/mod.rs` — register the `/trend` route
- `tests/api/remediation.rs` — add trend tests

## Files to Create
- `modules/fundamental/src/remediation/model/trend.rs` — `RemediationTrend`, `TrendPoint`
- `modules/fundamental/src/remediation/endpoints/trend.rs` — handler

## API Changes
- `GET /api/v2/remediation/trend?days={u32, default 30, max 365}` — NEW: returns
  `{ "points": [ { "date": "YYYY-MM-DD", "open": u64, "in_progress": u64, "resolved": u64 } ] }` with one point per day, oldest first, zero-filled.

## Implementation Notes
- **Data source (open question):** derive per-day counts from existing timestamps on `entity/src/sbom_advisory.rs` (e.g. correlation created / status-changed / resolved timestamps). Confirm available columns at implementation time; if historical status cannot be derived from existing data, stop and raise it on TC-9006 rather than adding a table (NFR: no new tables).
- Generate the day series in SQL (`generate_series`) and aggregate in one query to meet p95 < 500ms.
- Validate `days` (1–365); out-of-range returns 400 via `AppError`.
- Reuse the status mapping in `RemediationService` (Task 1).
- Per CONVENTIONS.md §Error handling: `Result<T, AppError>` with `.context()`. Applies: task modifies `modules/fundamental/src/remediation/endpoints/trend.rs` matching the convention's Rust handler scope.
- Per CONVENTIONS.md §Module pattern: keep model/service/endpoints separation. Applies: task modifies `modules/fundamental/src/remediation/model/trend.rs` matching the convention's domain module (`modules/**/*.rs`) scope. Example: `modules/fundamental/src/advisory/`.
- Per CONVENTIONS.md §Caching: configure `tower-http` caching in the route builder (trend data changes slowly). Applies: task modifies `modules/fundamental/src/remediation/endpoints/mod.rs` matching the convention's endpoint route builder scope.
- Per CONVENTIONS.md §Testing: `assert_eq!(resp.status(), StatusCode::OK)`. Applies: task modifies `tests/api/remediation.rs` matching the convention's `tests/api/*.rs` scope.
- Constraints (docs/constraints.md): §1.4/§1.5; §2.1–2.3; §3.1–3.3 (`--base main`); §5.1–5.4.

## Reuse Candidates
- `modules/fundamental/src/remediation/service/mod.rs::RemediationService` (Task 1) — status mapping
- `common/src/error.rs::AppError`

## Acceptance Criteria
- [ ] `GET /api/v2/remediation/trend` returns 30 daily points by default, oldest first
- [ ] Days without changes are zero-filled / carried correctly (no gaps in the series)
- [ ] `days` outside 1–365 returns 400
- [ ] No new tables or migrations introduced

## Test Requirements
- [ ] Integration test: seeded data with known timestamps produces expected per-day counts
- [ ] Integration test: default length is 30 points; `days=7` returns 7
- [ ] Integration test: invalid `days` returns 400

## Verification Commands
- `cargo test --test api remediation` — all remediation tests pass

## Documentation Updates
- `README.md` — add `/api/v2/remediation/trend` to the API endpoint list

## Dependencies
- Depends on: Task 1 — Add remediation module and GET /api/v2/remediation/summary endpoint
