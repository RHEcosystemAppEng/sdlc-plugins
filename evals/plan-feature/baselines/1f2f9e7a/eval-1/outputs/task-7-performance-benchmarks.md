# Task 7 — Performance benchmarks for advisory severity aggregation

**Summary**: TC-9001: Performance benchmarks for advisory severity aggregation endpoint
**Labels**: ai-generated-jira | **Priority**: Major | **Fix Versions**: RHTPA 1.5.0

## Repository
trustify-backend

## Target Branch
main

## Description
Run the **Performance Benchmarks** category from the repository's testing readiness template (`docs/testing-readiness.md`) against the changes delivered for Feature TC-9001. The Feature's non-functional requirement is p95 < 200ms for `GET /api/v2/sbom/{id}/advisory-summary` on SBOMs with up to 500 advisories. Its goal statement targets reducing advisory-summary load time from about 2s (multi-page client fetch) to under 200ms. This task validates those thresholds under load. It also checks for memory leaks (including unbounded cache growth) and confirms the aggregation query does not degrade as data volume grows.

## Acceptance Criteria
- [ ] API response time is within acceptable thresholds under load
- [ ] No memory leaks detected during sustained usage
- [ ] Database query performance does not degrade with increased data volume

## Test Requirements
- [ ] Load-test `GET /api/v2/sbom/{id}/advisory-summary` on an SBOM with 500 linked advisories (cold cache and warm cache separately), and assert p95 < 200ms on the uncached path, which is the Feature NFR
- [ ] Compare against the baseline of fetching all pages of the SBOM's advisories and counting client-side, and record the improvement versus the ~2s baseline
- [ ] Sustained-load run (e.g. 30+ minutes across many distinct SBOM IDs): server memory stays bounded, and the 5-minute-TTL cache evicts entries and does not grow without limit
- [ ] Run the aggregation query on datasets of increasing size (e.g. 50, 500, 5,000 advisories per SBOM, and a large total `sbom_advisory` table). Capture `EXPLAIN ANALYZE` and confirm index use on the `sbom_advisory` SBOM ID / advisory ID columns, with no sequential scans of the full join table.
- [ ] Measure the latency impact of cache invalidation on advisory ingestion throughput, and confirm it is not significant

## Dependencies
- Depends on: Task 1 — Add advisory severity aggregation model and SbomService method
- Depends on: Task 2 — Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache
- Depends on: Task 3 — Support optional threshold query parameter on advisory-summary (non-MVP)
- Depends on: Task 4 — Invalidate cached advisory summaries on advisory–SBOM link changes
