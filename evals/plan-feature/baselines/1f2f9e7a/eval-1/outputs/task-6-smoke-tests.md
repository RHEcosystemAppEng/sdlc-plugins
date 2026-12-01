# Task 6 — Smoke tests for advisory severity aggregation

**Summary**: TC-9001: Smoke tests for advisory severity aggregation endpoint
**Labels**: ai-generated-jira | **Priority**: Major | **Fix Versions**: RHTPA 1.5.0

## Repository
trustify-backend

## Target Branch
main

## Description
Run the **Smoke Tests** category from the repository's testing readiness template (`docs/testing-readiness.md`) against the changes delivered for Feature TC-9001. The new endpoint is `GET /api/v2/sbom/{id}/advisory-summary`, including the optional `threshold` parameter and cache invalidation on advisory ingestion. The goal is to confirm that the new endpoint works with valid inputs, that existing SBOM and advisory endpoints stay backward compatible, and that the end-to-end workflow (ingest SBOM, ingest/correlate advisories, query the summary) completes without errors.

## Acceptance Criteria
- [ ] All new API endpoints return successful responses with valid inputs
- [ ] All modified API endpoints maintain backward compatibility
- [ ] End-to-end workflow completes without errors

## Test Requirements
- [ ] `GET /api/v2/sbom/{id}/advisory-summary` returns 200 with `{ critical, high, medium, low, total }` for a valid, ingested SBOM with correlated advisories
- [ ] `GET /api/v2/sbom/{id}/advisory-summary?threshold=critical` returns 200 with only the critical bucket and total
- [ ] `GET /api/v2/sbom/{id}/advisory-summary` returns 404 for a non-existent SBOM ID
- [ ] Existing endpoints `GET /api/v2/sbom`, `GET /api/v2/sbom/{id}`, `GET /api/v2/advisory`, `GET /api/v2/advisory/{id}` return the same status codes and response shapes as before the feature (backward compatibility)
- [ ] End-to-end: ingest an SBOM, ingest advisories that correlate to it, call advisory-summary and verify counts match the unique correlated advisories by severity, ingest one more correlated advisory, and verify the summary updates (cache invalidated) without errors
- [ ] Summary counts match a manual count derived from the paginated advisory listing for the same SBOM

## Dependencies
- Depends on: Task 1 — Add advisory severity aggregation model and SbomService method
- Depends on: Task 2 — Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache
- Depends on: Task 3 — Support optional threshold query parameter on advisory-summary (non-MVP)
- Depends on: Task 4 — Invalidate cached advisory summaries on advisory–SBOM link changes
