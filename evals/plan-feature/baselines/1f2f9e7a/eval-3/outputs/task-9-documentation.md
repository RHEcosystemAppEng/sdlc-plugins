# Task 9 — Document the SBOM comparison endpoint and comparison UI

**Summary:** TC-9003: Document SBOM comparison endpoint and comparison workflow
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Critical (inherited from TC-9003)
**Fix Versions:** RHTPA 1.5.0 (inherited from TC-9003)
**Parent:** none (no Epic-level type discovered)

---

## Repository
trustify-backend

## Target Branch
TC-9003

## Description
Write documentation for TC-9003 (SBOM comparison view).

**What changed:** a new endpoint `GET /api/v2/sbom/compare?left={id1}&right={id2}` returns a structured diff between two SBOMs (added packages, removed packages, version changes, new vulnerabilities, resolved vulnerabilities, license changes), and a new UI page at `/sbom/compare` (reachable from "Compare selected" on the SBOM list) shows the diff side-by-side in collapsible sections, highlights new critical vulnerabilities, supports shareable URLs, and can export the diff as JSON or CSV.

**Doc impact type:** New Content.

**Details from Documentation Considerations:**
- Document the comparison endpoint and the comparison UI.
- User purpose: API consumers need an endpoint reference; UI users need a guide for the comparison workflow (select two SBOMs → Compare → review sections → share URL / export).
- Reference material: existing SBOM detail page documentation and the package/advisory data model docs.

Repository choice: the API reference lives with the backend (`trustify-backend`). If the UI user guide is maintained elsewhere (e.g., a product docs repo not in the Repository Registry), the implementer should flag this so a follow-up task can be created there.

Feature reference: TC-9003.

## Acceptance Criteria
- [ ] Endpoint reference documents path, `left`/`right` query parameters, the full response schema (all six categories and their fields), and 400/404 error behaviour
- [ ] A user guide describes the comparison workflow from the SBOM list page through the comparison view, including shareable URLs, critical-vulnerability highlighting, and JSON/CSV export
- [ ] Documentation states that the comparison is meaningful for SBOMs of the same product and notes behaviour for large diffs
- [ ] Documentation is consistent with the existing SBOM detail and package/advisory data model docs

## Test Requirements
- [ ] Verify every documented field and status code against the implemented endpoint (e.g., call it against a local instance)
- [ ] Walk through the documented UI workflow on a build of the `TC-9003` branch and confirm each step matches
- [ ] Verify links and examples render correctly

## Dependencies
- Depends on: Task 3 — Add GET /api/v2/sbom/compare endpoint with integration tests
- Depends on: Task 6 — Render SBOM diff sections (tables, count badges, critical highlight, virtualization)
- Depends on: Task 7 — Add two-SBOM selection and "Compare selected" action to SbomListPage
- Depends on: Task 8 — Add Export JSON/CSV dropdown to SBOM comparison page
