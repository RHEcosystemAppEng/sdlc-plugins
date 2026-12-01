# Task 4 — Invalidate cached advisory summaries on advisory–SBOM link changes

**Summary**: TC-9001: Invalidate cached advisory summaries when advisories are linked to an SBOM
**Labels**: ai-generated-jira | **Priority**: Major | **Fix Versions**: RHTPA 1.5.0

## Repository
trustify-backend

## Target Branch
main

## Description
TC-9001's non-functional requirements say the advisory ingestion pipeline must invalidate cached advisory-summary responses when new advisories are linked to an SBOM. Without this, the 5-minute cache from Task 2 can serve stale counts after ingestion. The cached summary is derived from the `sbom_advisory` join table, so every code path that writes `sbom_advisory` rows (or changes the severity of a linked advisory) must invalidate the cache entries for the affected SBOM IDs. That includes the primary advisory correlation path and the SBOM ingestion path, whichever entry point triggered it (upload API or background).

## Files to Modify
- `modules/ingestor/src/graph/advisory/mod.rs` — after the correlate step inserts `sbom_advisory` links (or updates a linked advisory's severity), invalidate cached summaries for each affected SBOM ID
- `modules/ingestor/src/graph/sbom/mod.rs` — check whether SBOM (re-)ingestion creates `sbom_advisory` links for already-known advisories. If it does, invalidate that SBOM's cached summary after the links are written.
- `modules/ingestor/src/service/mod.rs` — pass the advisory-summary cache handle into `IngestorService` so the graph layers can invalidate
- `modules/ingestor/Cargo.toml` — add a dependency on the crate that exposes the cache handle/key helper, if it is not already a dependency
- `server/src/main.rs` — share one cache instance between the sbom endpoint route builder and the ingestor service

## Implementation Notes
- Shared-artifact paths covered by this task (from the impact map):
  - **Primary writer**: advisory correlate in `modules/ingestor/src/graph/advisory/mod.rs`.
  - **Secondary writer**: SBOM ingestion in `modules/ingestor/src/graph/sbom/mod.rs`.
  - **On-demand entry**: `IngestorService` in `modules/ingestor/src/service/mod.rs`, which both upload and background ingestion go through.
  
  Put the invalidation call in the graph layer so every entry point is covered.
- Invalidate **after** the DB transaction that writes `sbom_advisory` commits. Invalidating before commit lets a concurrent request repopulate the cache with pre-commit data.
- Invalidate all cached variants for the SBOM, including the `?threshold=` variants from Task 3, using the key helper exposed in Task 2 (`modules/fundamental/src/sbom/endpoints/mod.rs`). Prefer deleting by SBOM-ID prefix.
- Fail-closed: if invalidation fails, log at `warn`/`error` with the SBOM ID and propagate an error so the failure is visible. Do not swallow it and leave stale entries silently. Ingestion itself should not be rolled back, because the data is already committed. Count invalidation failures as a metric and log them, so a no-op invalidation cannot pass silently.
- If `tower-http`'s caching layer does not support targeted invalidation, wrap the cache in a small shared store keyed by SBOM ID (for example a `moka`/`DashMap` store already used in the workspace, if any) that both the endpoint and the ingestor reference. Confirm the actual cache crate during implementation and keep Task 2's 5-minute TTL.
- Per CONVENTIONS.md §Error handling: invalidation failures are wrapped with `.context()` into `AppError`. Applies: task modifies `modules/ingestor/src/graph/advisory/mod.rs` matching the convention's Rust (`.rs`) handler/service scope.
- Per CONVENTIONS.md §Caching: reuse the cache configured in the endpoint route builder. Do not introduce a second cache for the same data. Applies: task modifies `server/src/main.rs` matching the convention's Rust route-mounting/cache configuration scope.
- Per CONVENTIONS.md §Testing: integration tests go in `tests/api/advisory.rs` / `tests/api/sbom.rs` against the real PostgreSQL test DB. Applies: task modifies `modules/ingestor/src/graph/advisory/mod.rs` matching the convention's Rust (`.rs`) backend code scope.
- Constraints (docs/constraints.md):
  - §2: Conventional Commits, Jira ID in the footer, `Assisted-by:` trailer.
  - §3: `--base main`, and the PR link is posted to Jira.
  - §5: scoped to the listed files, inspect before modifying, trace the full data flow (ingest → link → invalidate → next read recomputes) per §5.6, and keep parity across both ingestion paths per §5.8.

## Reuse Candidates
- `modules/ingestor/src/graph/advisory/mod.rs` — existing correlate step (the hook point)
- `modules/ingestor/src/service/mod.rs::IngestorService` — existing dependency-injection point for shared state
- `modules/fundamental/src/sbom/endpoints/mod.rs` — cache handle and key helper from Task 2

## Acceptance Criteria
- [ ] Ingesting an advisory that gets linked to SBOM X invalidates SBOM X's cached summary. The next `GET /api/v2/sbom/X/advisory-summary` reflects the new advisory immediately (within the 5-minute TTL).
- [ ] Re-ingesting an existing linked advisory with a changed severity invalidates the summaries of all SBOMs linked to it
- [ ] If SBOM ingestion writes `sbom_advisory` links, re-ingesting that SBOM invalidates its cached summary
- [ ] Invalidation clears all cached variants for the SBOM, including `?threshold=` variants
- [ ] Invalidation runs after the link-writing transaction commits
- [ ] Invalidation failures are logged with the SBOM ID and surfaced as errors/metrics, never silently ignored
- [ ] Cached summaries for unaffected SBOMs are not invalidated

## Test Requirements
- [ ] Integration test in `tests/api/advisory.rs`: prime the cache for SBOM X, ingest an advisory that correlates to X, and assert the next summary call shows the incremented count
- [ ] Integration test: changing a linked advisory's severity via re-ingest moves the count between buckets on the next call
- [ ] Integration test in `tests/api/sbom.rs`: re-ingest SBOM path invalidates (or document in the test why the path does not write links)
- [ ] Integration test: an unrelated SBOM's cached summary stays the same (no over-invalidation)
- [ ] Test: a simulated invalidation failure produces an error log/return rather than silent success

## Verification Commands
- `cargo test --test api advisory` — invalidation tests pass
- `cargo test --test api sbom` — SBOM regression and invalidation tests pass

## Dependencies
- Depends on: Task 2 — Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache
