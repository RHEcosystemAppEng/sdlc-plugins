# Task 10 — Merge feature branch TC-9003 to main

**Summary:** Merge feature branch TC-9003 to main
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Critical (inherited from TC-9003)
**Fix Versions:** RHTPA 1.5.0 (inherited from TC-9003)
**Parent:** none (no Epic-level type discovered)

---

## Repository
trustify-ui

## Target Branch
main

## Bookend Type
merge-branch

## Description
Create a PR to merge feature branch `TC-9003` into `main`. The PR description should summarize all changes made across the feature's tasks:

- Backend (trustify-backend): `SbomComparison` diff model and `SbomService::compare` (Task 2); `GET /api/v2/sbom/compare` endpoint with integration tests (Task 3); documentation (Task 9)
- Frontend (trustify-ui): comparison API types/client/hook (Task 4); `/sbom/compare` page shell with selectors, URL state, empty/loading/error states (Task 5); six diff sections with critical highlighting and virtualization (Task 6); "Compare selected" on the SBOM list page (Task 7); JSON/CSV export (Task 8)

Because the frontend depends on the new backend endpoint, the `trustify-backend` `TC-9003` branch must be merged to its `main` before or together with this PR (see the "Multi-repo feature-branch note" in the impact map).

## Acceptance Criteria
- [ ] A PR from `TC-9003` to `main` is open and ready for review in trustify-ui
- [ ] The PR description summarizes all intermediate task changes

## Test Requirements
- [ ] Verify all intermediate task PRs (Tasks 2–9) have been merged into the feature branch before creating the merge PR
- [ ] Verify CI passes on the `TC-9003` branch

## Dependencies
- Depends on: Task 2 — Add SBOM comparison diff model and SbomService::compare
- Depends on: Task 3 — Add GET /api/v2/sbom/compare endpoint with integration tests
- Depends on: Task 4 — Add SBOM comparison API types, compareSboms() and useSbomComparison hook
- Depends on: Task 5 — Add SBOM comparison page shell, toolbar selectors and URL-shareable state
- Depends on: Task 6 — Render SBOM diff sections (tables, count badges, critical highlight, virtualization)
- Depends on: Task 7 — Add two-SBOM selection and "Compare selected" action to SbomListPage
- Depends on: Task 8 — Add Export JSON/CSV dropdown to SBOM comparison page
- Depends on: Task 9 — Document SBOM comparison endpoint and comparison workflow
