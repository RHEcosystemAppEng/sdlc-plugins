# Task 2 — Rank search results by relevance

**Summary:** TC-9002: Order /api/v2/search results by full-text relevance score
**Labels:** ai-generated-jira
**Priority:** Normal (inherited from TC-9002)
**Fix Versions:** RHTPA 1.6.0 (inherited from TC-9002, fixVersion scope = both)

## Repository
trustify-backend

## Target Branch
main

## Description
Addresses the TC-9002 MVP requirement "Results should be more relevant". The Feature reports that "users complain about irrelevant results" but provides no example queries, no definition of relevance, and no expected result ordering.

**Assumption (pending clarification, see impact map Open Questions Q3):** "irrelevant results" means that matching results are returned in an arbitrary or insertion order, so the best matches are not at the top. This task makes `GET /api/v2/search` order results by a PostgreSQL full-text relevance score (`ts_rank` over the same `to_tsvector` expression already used for matching) and exposes that score in each result item so clients and tests can verify ordering.

If product clarification reveals a different meaning (e.g., wrong entity types returned, missing synonym/fuzzy matching, stale data), this task must be re-scoped before implementation.

## Files to Modify
- `modules/search/src/service/mod.rs` — compute a relevance score with `ts_rank` and order results by it (descending), with a stable tie-breaker
- `modules/search/src/endpoints/mod.rs` — include the relevance `score` field in the serialized response items
- `tests/api/search.rs` — add relevance-ordering integration tests

## API Changes
- `GET /api/v2/search` — MODIFY: results are ordered by relevance (highest first) by default; each result item gains a `score: f32` field. Response remains wrapped in `PaginatedResults<T>`.

## Implementation Notes
- Inspect `SearchService` in `modules/search/src/service/mod.rs` to locate the existing full-text match expression; reuse that exact expression inside `ts_rank(...)` so the GIN indexes from Task 1 remain usable for the match predicate.
- Use a deterministic tie-breaker (e.g., entity id) after the score so pagination is stable across pages.
- If the endpoint currently accepts a `sort` parameter via the shared helpers in `common/src/db/query.rs`, keep it working: an explicit `sort` overrides the default relevance ordering. Do not reimplement sorting — extend the shared helper usage.
- Per CONVENTIONS.md §Response Types: list endpoints return `PaginatedResults<T>`; keep the search response wrapped in `PaginatedResults<T>` from `common/src/model/paginated.rs` and add `score` to the item type only.
  Applies: task modifies `modules/search/src/endpoints/mod.rs` matching the convention's list endpoint scope.
- Per CONVENTIONS.md §Error Handling: handlers return `Result<T, AppError>` with `.context()` wrapping; any new query error path in the service must propagate as `AppError` (`common/src/error.rs`).
  Applies: task modifies `modules/search/src/service/mod.rs` matching the convention's handler/service Rust code scope.
- Per CONVENTIONS.md §Testing: integration tests in `tests/api/` hit a real PostgreSQL test database and use the `assert_eq!(resp.status(), StatusCode::OK)` pattern.
  Applies: task modifies `tests/api/search.rs` matching the convention's integration test scope. Example: existing tests in `tests/api/search.rs`.
- Adding a field to the response is additive (non-breaking); existing clients that ignore unknown fields are unaffected.
- Constraints (docs/constraints.md): §2.1–2.3 commit rules, §3.1/§3.3 PR rules (`--base main`), §5.1–5.4 code change rules.

## Reuse Candidates
- `common/src/db/query.rs` — shared filtering/pagination/sorting helpers; use for ordering/pagination rather than custom SQL ordering code
- `common/src/model/paginated.rs::PaginatedResults` — response wrapper to keep
- `modules/advisory/src/service/advisory.rs::AdvisoryService` (search method) — existing advisory-level search logic; check whether it already ranks results and align behavior to avoid two divergent relevance implementations

## Acceptance Criteria
- [ ] `GET /api/v2/search?q=<term>` returns results ordered by descending relevance score
- [ ] Each result item includes a numeric `score` field
- [ ] An item whose searchable text matches the query term exactly/more frequently ranks above an item with a weaker match
- [ ] Ordering is stable across pages (deterministic tie-breaker)
- [ ] An explicit `sort` parameter (if supported today) still overrides the default relevance order
- [ ] Response is still a `PaginatedResults<T>`; existing search tests pass

## Test Requirements
- [ ] Integration test: seed two entities, one strong and one weak match for a term; assert the strong match is first and has the higher `score`
- [ ] Integration test: paginate a result set with tied scores and assert no duplicates/omissions across pages
- [ ] Integration test: assert `score` is present on every returned item
- [ ] Existing `tests/api/search.rs` tests pass

## Verification Commands
- `cargo test --manifest-path tests/Cargo.toml search` — all search integration tests pass

## Documentation Updates
- `README.md` — document that `/api/v2/search` results are relevance-ordered and include a `score` field (if the README documents API endpoints)

## Dependencies
- Depends on: Task 1 — Add full-text search indexes for searchable entities (soft dependency for performance only; the code is functionally correct without the indexes)
