# Task 4 — Replace advisory_status joins with the advisory.status enum column in service, endpoints, and search

**Summary:** TC-9005: Queries — remove advisory_status join from advisory service, endpoints, and search
**Issue type:** Task
**Parent (Epic):** Epic 2 — TC-9005: Query and ingestion migration
**Labels:** ai-generated-jira
**Priority:** High (inherited from TC-9005)
**Fix Versions:** RHTPA 2.0.0 (inherited from TC-9005; fixVersion scope = both)

---

## Repository
trustify-backend

## Target Branch
TC-9005

## Description
Update every advisory read path to use the new `advisory.status` enum column (Task 3's `entity::advisory::AdvisoryStatus`) instead of joining `advisory_status` through `status_id`. This removes the join from the list, get, and search queries, which is the source of the ~40ms p95 regression on `GET /api/v2/advisory` (UC-1). The status filter becomes a direct `WHERE advisory.status = 'Fixed'` predicate.

The public API response shape must stay identical: `status` is still serialized as the same string (`"New"`, `"Analyzing"`, `"Fixed"`, `"Rejected"`).

This delivers the TC-9005 requirement "Update all advisory queries to use the new `status` column instead of the join (includes service layer and endpoints)".

## Files to Modify
- `modules/fundamental/src/advisory/service/advisory.rs` — `AdvisoryService` fetch/list/search: remove the `advisory_status` join / `find_also_related`, select `advisory::Column::Status` directly, and apply the status filter as `advisory::Column::Status.eq(AdvisoryStatus::…)`
- `modules/fundamental/src/advisory/model/summary.rs` — `AdvisorySummary`: build `status` from `advisory::Model.status` (via `AdvisoryStatus` string conversion) instead of from the joined `advisory_status` model, and keep the serialized field type as `String`
- `modules/fundamental/src/advisory/model/details.rs` — `AdvisoryDetails`: same change as `AdvisorySummary`
- `modules/fundamental/src/advisory/endpoints/list.rs` — `GET /api/v2/advisory`: parse the `status` filter query value into `AdvisoryStatus`. An unknown value returns `400 Bad Request` through `AppError` and is never silently ignored
- `modules/fundamental/src/advisory/endpoints/get.rs` — `GET /api/v2/advisory/{id}`: remove any join or status lookup and use the entity field
- `modules/search/src/service/mod.rs` — `SearchService` full-text search across entities: replace any advisory status join or `status_id` reference with the `advisory.status` column
- `tests/api/advisory.rs` — update fixtures and setup that insert `advisory_status` rows or `status_id`, and add status-filter and response-shape tests
- `tests/api/search.rs` — update advisory fixtures that set `status_id`, and assert that search results still return the status string

## API Changes
- `GET /api/v2/advisory` — MODIFY (internal only): the status filter is applied on `advisory.status` without a join. Response shape is unchanged (`PaginatedResults<AdvisorySummary>`, `status: String`). Invalid `status` filter values return 400 instead of an empty or unfiltered list
- `GET /api/v2/advisory/{id}` — MODIFY (internal only): no join. Response shape is unchanged (`AdvisoryDetails.status: String`)
- `GET /api/v2/search` — MODIFY (internal only): advisory hits read status from the column. Response shape is unchanged

## Implementation Notes
- **Cross-cutting call-site enumeration:** Task 3 removes `advisory_status::Entity` and `advisory::Column::StatusId`. Based on the repository structure, the call sites in the read path are the six source files and two test files listed in Files to Modify. Before you start, run `grep -rn "advisory_status\|status_id\|StatusId" modules/ common/ server/ tests/` and treat the result as authoritative:
  - If the search turns up any additional read-path consumer, add it to this task and to the PR description. A likely candidate is `modules/fundamental/src/sbom/service/sbom.rs`, if `SbomDetails` embeds advisory status through `sbom_advisory`.
  - `modules/ingestor/` matches belong to Task 5. Do not change them here.
  - No consumer may be left on the old join.
- **Filtering via shared helpers:** apply the status filter through the shared filtering helpers in `common/src/db/query.rs` (the same mechanism the list endpoint already uses for pagination and sorting). Do not hand-build a new filter path. The filter value must be converted to `AdvisoryStatus` so SeaORM emits a typed enum comparison (`status = 'Fixed'::advisory_status_enum`) and never a string-vs-enum mismatch.
- **Fail-closed filter parsing:** an unrecognized `status` value (for example `?status=closed`) must not quietly produce an empty `200` result or drop the filter and return everything. Return `AppError` (400) from `endpoints/list.rs`.
- **Response stability:** keep `AdvisorySummary.status` / `AdvisoryDetails.status` typed as `String` in the API model, populated from `AdvisoryStatus`'s `Display` / `as_str()` (Task 3). That way the JSON is byte-identical for clients (Feature: "No user-facing API changes").
- **List endpoint wrapper:** keep returning `PaginatedResults<AdvisorySummary>` from `common/src/model/paginated.rs`. Do not change the wrapper.
- **Caching:** `tower-http` caching configuration lives in the endpoint route builders (`modules/fundamental/src/advisory/endpoints/mod.rs`). No change is expected. Do not modify it unless a cache key depends on the status join.
- Per CONVENTIONS.md §Error handling: all handlers return `Result<T, AppError>` with `.context()` wrapping. Return the invalid-status-filter error as an `AppError` variant. Applies: task modifies `modules/fundamental/src/advisory/endpoints/list.rs` matching the convention's Rust (`.rs`) endpoint handler scope.
- Per CONVENTIONS.md §Query helpers: use the shared filtering/pagination/sorting helpers in `common/src/db/query.rs` for the status predicate. Applies: task modifies `modules/fundamental/src/advisory/service/advisory.rs` matching the convention's Rust (`.rs`) service query scope.
- Per CONVENTIONS.md §Response types: list endpoints return `PaginatedResults<T>`. Keep `GET /api/v2/advisory` returning `PaginatedResults<AdvisorySummary>`. Applies: task modifies `modules/fundamental/src/advisory/endpoints/list.rs` matching the convention's Rust (`.rs`) list endpoint scope.
- Per CONVENTIONS.md §Module pattern: keep changes inside the existing `model/` + `service/` + `endpoints/` split of `modules/fundamental/src/advisory/`. Put the status conversion in `model/` and the query in `service/`, not in handlers. Applies: task modifies `modules/fundamental/src/advisory/model/summary.rs` matching the convention's Rust (`.rs`) domain module scope.
- Per CONVENTIONS.md §Testing: integration tests in `tests/api/` hit a real PostgreSQL test database and use the `assert_eq!(resp.status(), StatusCode::OK)` pattern. Follow the existing tests in `tests/api/advisory.rs`. Applies: task modifies `tests/api/advisory.rs` matching the convention's Rust (`.rs`) integration test scope.
- Constraints (docs/constraints.md):
  - §1.4/§5.1: scope limited to the listed files, plus any call sites discovered by the grep above, which must be documented in the PR.
  - §2.1–2.3: commit rules.
  - §3.3: `gh pr create --base TC-9005`.
  - §5.4: reuse `common/src/db/query.rs`.
  - §5.6: trace the status from DB column → service → model → JSON.
  - §5.8: parity between list, get, and search on how status is read.

## Reuse Candidates
- `common/src/db/query.rs` — shared filtering, pagination, and sorting helpers. Use it for the status equality filter.
- `common/src/model/paginated.rs::PaginatedResults` — existing list response wrapper (unchanged)
- `common/src/error.rs::AppError` — error type for invalid status filter values (400)
- `entity/src/advisory.rs::AdvisoryStatus` (from Task 3) — typed enum plus string conversion. Use it instead of re-implementing a status string mapping in the service or model.
- `modules/fundamental/src/sbom/service/sbom.rs::SbomService` — sibling service showing the list/fetch query style without lookup-table joins

## Acceptance Criteria
- [ ] `AdvisoryService` list/fetch/search no longer join `advisory_status` or reference `status_id`
- [ ] `GET /api/v2/advisory?status=Fixed` returns only advisories with `status = Fixed`, using a direct column predicate (no join in the generated SQL)
- [ ] `GET /api/v2/advisory?status=<unknown>` returns 400 with an `AppError` body. It does not return an empty 200 result or an unfiltered list
- [ ] `GET /api/v2/advisory` response JSON shape is unchanged, and `status` is a string with one of `New`, `Analyzing`, `Fixed`, `Rejected`
- [ ] `GET /api/v2/advisory/{id}` returns `AdvisoryDetails` with an unchanged shape and the correct status string, with no join
- [ ] `SearchService` advisory results read status from `advisory.status`, with no join and an unchanged response shape
- [ ] `tests/api/advisory.rs` and `tests/api/search.rs` fixtures no longer create `advisory_status` rows or set `status_id`
- [ ] `grep -rn "advisory_status::\|StatusId" modules/fundamental modules/search tests` returns no matches

## Test Requirements
- [ ] Integration test (`tests/api/advisory.rs`): seed advisories with all four statuses. For each status, `GET /api/v2/advisory?status=<s>` returns 200 and exactly the matching advisories
- [ ] Integration test: `GET /api/v2/advisory?status=Bogus` returns 400 (fail-closed: not an empty 200, not an unfiltered list)
- [ ] Integration test: the `GET /api/v2/advisory` and `GET /api/v2/advisory/{id}` response bodies contain `status` as a string, with the same field name and values as before the change (snapshot or explicit field assertions)
- [ ] Integration test (`tests/api/search.rs`): a search hitting an advisory returns its status string correctly
- [ ] Existing advisory and search integration tests pass after fixture updates

## Verification Commands
- `cargo test -p tests --test api` (or the workspace equivalent `cargo test --workspace`) — advisory and search API tests pass
- `curl -s "http://localhost:8080/api/v2/advisory?status=Fixed" | jq '.items[].status' | sort -u` — prints only `"Fixed"`
- `curl -s -o /dev/null -w "%{http_code}" "http://localhost:8080/api/v2/advisory?status=Bogus"` — prints `400`

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9005 from main
- Depends on: Task 3 — Entity (`AdvisoryStatus` enum and the removed `status_id`)
