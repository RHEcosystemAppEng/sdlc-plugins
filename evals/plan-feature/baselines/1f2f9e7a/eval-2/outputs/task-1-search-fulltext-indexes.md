# Task 1 — Add full-text search indexes for searchable entities

**Summary:** TC-9002: Add GIN full-text indexes for SBOM, advisory, and package search
**Labels:** ai-generated-jira
**Priority:** Normal (inherited from TC-9002)
**Fix Versions:** RHTPA 1.6.0 (inherited from TC-9002, fixVersion scope = both)

## Repository
trustify-backend

## Target Branch
main

## Description
Addresses the TC-9002 MVP requirement "Search should be faster". The Feature states that search is "too slow" but gives no latency target, no slow query examples, and no dataset size. This task takes the lowest-risk, evidence-independent step: ensure the columns that `SearchService` queries for full-text search across SBOMs, advisories, and packages are backed by PostgreSQL GIN expression indexes, so search queries stop doing sequential scans.

**Assumption (pending clarification, see impact map Open Questions Q1/Q2):** the slowness is caused by database query cost in `SearchService`, not by network, serialization, or frontend rendering. The implementer must confirm this by running `EXPLAIN ANALYZE` on the queries issued by `SearchService` before writing the migration, and must index only the columns those queries actually filter on.

Expression indexes (`CREATE INDEX ... USING GIN (to_tsvector('english', <column>))`) are used instead of adding new generated `tsvector` columns, so no other task's code depends on a schema change landing first (keeps delivery direct-to-main).

## Files to Modify
- `migration/src/lib.rs` — register the new migration in the migrator list

## Files to Create
- `migration/src/m0002_search_indexes/mod.rs` — migration creating GIN full-text expression indexes on the text columns searched by `SearchService` (SBOM, advisory, package entities) with a matching `down()` that drops them

## Implementation Notes
- Inspect `modules/search/src/service/mod.rs` (`SearchService`) first to identify the exact tables/columns and the text-search expression used in its queries. The index expression must match the query expression exactly (same `to_tsvector` configuration and column), otherwise PostgreSQL will not use it.
- Relevant entities: `entity/src/sbom.rs`, `entity/src/advisory.rs`, `entity/src/package.rs` (SeaORM entities) — use their table/column identifiers in the migration rather than hard-coded strings where the existing migration does so.
- Follow the structure of the existing migration `migration/src/m0001_initial/mod.rs` (SeaORM `MigrationTrait` with `up`/`down`).
- Per CONVENTIONS.md §Framework: use SeaORM migration APIs for schema changes.
  Applies: task modifies `migration/src/m0002_search_indexes/mod.rs` matching the convention's SeaORM database code scope.
  Example: `migration/src/m0001_initial/mod.rs`.
- Do not add new columns; do not change entity structs — this keeps the change additive and independent of Tasks 2–4.
- Constraints (docs/constraints.md): commits follow Conventional Commits, reference the Jira task in the footer, and include an `Assisted-by:` trailer (§2.1–2.3); PR branch named after the Jira task and `gh pr create --base main` (§3.1, §3.3); changes limited to the files listed here, inspect before modifying, reuse existing code (§5.1–5.4).

## Reuse Candidates
- `migration/src/m0001_initial/mod.rs` — existing migration pattern to replicate for `up`/`down`
- `modules/search/src/service/mod.rs::SearchService` — source of truth for which columns/expressions need indexes

## Acceptance Criteria
- [ ] A new migration `m0002_search_indexes` is registered in `migration/src/lib.rs` and applies cleanly on a database migrated with `m0001_initial`
- [ ] The migration's `down()` drops every index it creates (migration is reversible)
- [ ] For each query issued by `SearchService`, `EXPLAIN` shows an index scan on the new GIN index instead of a sequential scan on the searched table
- [ ] No existing search, SBOM, advisory, or package integration test regresses

## Test Requirements
- [ ] Run the migration up and down against the PostgreSQL test database and assert both succeed
- [ ] Existing `tests/api/search.rs` integration tests pass unchanged after the migration
- [ ] Record before/after `EXPLAIN ANALYZE` output for the search queries in the PR description (baseline evidence for TC-9002 "faster" requirement)

## Verification Commands
- `cargo test --manifest-path tests/Cargo.toml search` — all search integration tests pass
- `cargo test --manifest-path migration/Cargo.toml` — migration crate builds and its tests pass

## Dependencies
- None
