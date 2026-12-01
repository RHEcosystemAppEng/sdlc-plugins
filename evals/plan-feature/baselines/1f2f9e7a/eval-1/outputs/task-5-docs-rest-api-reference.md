# Task 5 — Document advisory-summary endpoint in REST API reference

**Summary**: TC-9001: Document GET /api/v2/sbom/{id}/advisory-summary in REST API reference
**Labels**: ai-generated-jira | **Priority**: Major | **Fix Versions**: RHTPA 1.5.0

## Repository
trustify-backend

## Target Branch
main

## Description
Update the REST API reference documentation for the new advisory severity aggregation endpoint introduced by Feature TC-9001.

**What changed**: a new endpoint, `GET /api/v2/sbom/{id}/advisory-summary`, returns the counts of unique advisories by severity for an SBOM: `{ critical, high, medium, low, total }`. It returns 404 when the SBOM does not exist and caches responses for 5 minutes, with cached entries invalidated when new advisories are linked to the SBOM. It also accepts an optional `?threshold=<critical|high|medium|low>` query parameter that returns only buckets at or above the threshold (400 on invalid values).

**Doc impact type**: Updates to existing content.

**Details from Documentation Considerations**:
- Add the endpoint to the REST API reference.
- User purpose: API consumers need the endpoint path, parameters, and response shape.
- Reference material: the existing SBOM advisory endpoint documentation (`GET /api/v2/sbom/{id}/advisories`). Follow its structure.

Reference: TC-9001.

## Acceptance Criteria
- [ ] The REST API reference documents `GET /api/v2/sbom/{id}/advisory-summary`, including the path parameter `id`
- [ ] The response shape `{ critical, high, medium, low, total }` is documented with an example, including the note that counts are deduplicated by advisory ID
- [ ] The 404 behaviour for unknown SBOM IDs is documented
- [ ] The 5-minute caching behaviour and invalidation on advisory ingestion are documented
- [ ] The optional `threshold` query parameter, its allowed values, filtered response example, and 400 on invalid input are documented
- [ ] The documentation matches the structure of the existing SBOM advisory endpoint docs

## Test Requirements
- [ ] Verify the documented path, parameters, status codes, and response fields match the implemented endpoint behaviour (run the endpoint against seeded data and compare)
- [ ] Verify the documented examples are valid JSON and consistent with the actual response
- [ ] Verify the threshold semantics in the docs match Task 3's implementation

## Dependencies
- Depends on: Task 1 — Add advisory severity aggregation model and SbomService method
- Depends on: Task 2 — Add GET /api/v2/sbom/{id}/advisory-summary endpoint with 5-minute cache
- Depends on: Task 3 — Support optional threshold query parameter on advisory-summary (non-MVP)
- Depends on: Task 4 — Invalidate cached advisory summaries on advisory–SBOM link changes
