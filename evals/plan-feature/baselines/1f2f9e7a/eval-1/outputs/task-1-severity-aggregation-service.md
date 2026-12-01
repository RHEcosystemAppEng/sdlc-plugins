# Task 1 — Add advisory severity aggregation model and SbomService method

**Summary**: TC-9001: Add advisory severity aggregation model and SbomService method
**Labels**: ai-generated-jira | **Priority**: Major | **Fix Versions**: RHTPA 1.5.0

## Repository
trustify-backend

## Target Branch
main

## Description
Add a server-side aggregation that counts the unique vulnerability advisories affecting an SBOM, grouped by severity (Critical, High, Medium, Low), plus a total. This is the data layer for the new `GET /api/v2/sbom/{id}/advisory-summary` endpoint (TC-9001). It replaces client-side counting that currently pages through every advisory for an SBOM. The aggregation must use the existing SBOM–advisory relationship table (no new tables) and must report "not found" when the SBOM ID does not exist, so the endpoint can return 404.

## Files to Modify
- `modules/fundamental/src/sbom/model/mod.rs` — export the new `AdvisorySeveritySummary` model
- `modules/fundamental/src/sbom/service/sbom.rs` — add `SbomService::advisory_severity_summary(sbom_id)` aggregation method

## Files to Create
- `modules/fundamental/src/sbom/model/advisory_summary.rs` — `AdvisorySeveritySummary { critical: u64, high: u64, medium: u64, low: u64, total: u64 }` response model (Serialize, plus ToSchema/OpenAPI derive if sibling models use it)

## Implementation Notes
- Data source: join `entity/src/sbom_advisory.rs` (SBOM–Advisory join table) to `entity/src/advisory.rs` on advisory ID, filtered by SBOM ID. Count **distinct advisory IDs** per severity (`COUNT(DISTINCT advisory.id) ... GROUP BY severity`) so an advisory linked to the SBOM more than once (for example through several packages) is counted once. Do the aggregation in SQL through SeaORM, not by loading rows into memory. This is needed for the p95 < 200ms target at 500 advisories.
- Severity values: reuse the severity type/field already on `AdvisorySummary` in `modules/fundamental/src/advisory/model/summary.rs`. Do not define a new severity enum. Map the stored values to the four buckets.
- `total` = count of unique advisories linked to the SBOM. Advisories with no severity, or a severity outside Critical/High/Medium/Low, count toward `total` but not toward any bucket. Document this in the model's doc comment.
- Not-found handling: first check that the SBOM exists, using the same lookup `SbomService` uses for fetch (the one behind `GET /api/v2/sbom/{id}` in `modules/fundamental/src/sbom/endpoints/get.rs`). Return the not-found variant of `AppError` (`common/src/error.rs`) so the handler produces 404. An existing SBOM with zero advisories must return all zeros, not an error.
- The Feature says the frontend currently uses `GET /api/v2/sbom/{id}/advisories`, but that handler is not in `modules/fundamental/src/sbom/endpoints/` (only `list.rs` and `get.rs`). Before writing the join, locate the existing SBOM→advisory query (check `advisory/service/advisory.rs` and `sbom/service/sbom.rs`) and reuse its join/filter logic.
- Use the shared helpers in `common/src/db/query.rs` for the SBOM ID filter where they fit.
- Per CONVENTIONS.md §Module pattern: put the model under `model/` and the query under `service/`, following the existing `sbom/model/summary.rs` and `sbom/service/sbom.rs` split. Applies: task modifies `modules/fundamental/src/sbom/service/sbom.rs` matching the convention's Rust domain module (`model/ + service/ + endpoints/`) scope.
- Per CONVENTIONS.md §Error handling: return `Result<AdvisorySeveritySummary, AppError>` and wrap database errors with `.context()`, as `SbomService` fetch does. Applies: task modifies `modules/fundamental/src/sbom/service/sbom.rs` matching the convention's Rust handler/service (`.rs`) scope.
- Per CONVENTIONS.md §Testing: add integration tests in `tests/api/sbom.rs` against the real PostgreSQL test database. Applies: task modifies `modules/fundamental/src/sbom/service/sbom.rs` matching the convention's Rust (`.rs`) backend code scope.
- Constraints (docs/constraints.md):
  - §2: commits use Conventional Commits, reference the Jira task in the footer, and include an `Assisted-by:` trailer.
  - §3: PR uses `--base main`, and the PR link is posted to the Jira task.
  - §5: keep changes to the listed files, inspect code before modifying, reuse existing helpers (no duplicated SBOM→advisory join), and compare with sibling `SbomService` methods for parity in error handling and logging.
  - §1.4/1.5: implement-task stays in scope and inspects before modifying.

## Reuse Candidates
- `modules/fundamental/src/advisory/model/summary.rs::AdvisorySummary` — already has the `severity` field. Reuse its severity type for bucket mapping.
- `entity/src/sbom_advisory.rs` — existing SBOM–Advisory join entity. This is the only data source needed.
- `modules/fundamental/src/sbom/service/sbom.rs::SbomService` — existing fetch logic for the SBOM-exists / not-found check.
- `common/src/db/query.rs` — shared filtering helpers.
- `common/src/error.rs::AppError` — not-found error variant.

## Acceptance Criteria
- [ ] `AdvisorySeveritySummary` exists with fields `critical`, `high`, `medium`, `low`, `total` and serializes to `{ "critical": N, "high": N, "medium": N, "low": N, "total": N }`
- [ ] `SbomService::advisory_severity_summary` returns correct per-severity counts for an SBOM, using only existing tables (no migration added)
- [ ] An advisory linked to the same SBOM more than once is counted exactly once (deduplicated by advisory ID)
- [ ] A non-existent SBOM ID returns the `AppError` not-found variant
- [ ] An existing SBOM with no advisories returns all-zero counts
- [ ] Aggregation runs as a single grouped SQL query (no per-advisory loading in Rust)

## Test Requirements
- [ ] Integration test in `tests/api/sbom.rs`: SBOM with advisories across all four severities returns the expected counts and total
- [ ] Integration test: the same advisory linked twice to one SBOM counts once
- [ ] Integration test: unknown SBOM ID yields not-found
- [ ] Integration test: SBOM with zero advisories yields all zeros
- [ ] Integration test: advisory with no or unknown severity counts toward `total` only

## Verification Commands
- `cargo build -p trustify-module-fundamental` — compiles without errors (adjust crate name to the one in `modules/fundamental/Cargo.toml`)
- `cargo test --test api sbom` — new aggregation tests pass

## Dependencies
- None
