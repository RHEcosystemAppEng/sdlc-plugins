# Task 1 — Create feature branch TC-9003 from main

**Summary:** Create feature branch TC-9003 from main
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Critical (inherited from TC-9003)
**Fix Versions:** RHTPA 1.5.0 (inherited from TC-9003; fixVersion scope = both)
**Parent:** none (no Epic-level type discovered — Feature → Task hierarchy)

---

## Repository
trustify-ui

## Target Branch
main

## Bookend Type
create-branch

## Description
Create and push the feature branch `TC-9003` from the latest `main`. All subsequent implementation tasks will target this branch.

TC-9003 (SBOM comparison view) was planned in `feature-branch` mode because the new frontend comparison page (Tasks 4–8) consumes a new backend endpoint (`GET /api/v2/sbom/compare`, Tasks 2–3) that does not yet exist on `main`; merging either side alone would leave `main` with a UI that calls a missing endpoint (atomicity indicator: tightly coupled feature components).

This bookend is assigned to `trustify-ui`, the repository where the majority of implementation tasks land (5 of the 8 intermediate tasks: Tasks 4–8). Note: Tasks 2, 3 and 9 target the `TC-9003` branch in `trustify-backend`; that branch must also exist there before those tasks start (see the "Multi-repo feature-branch note" in the impact map).

## Acceptance Criteria
- [ ] The feature branch `TC-9003` exists and is pushed to the remote of `trustify-ui`
- [ ] The branch was created from the latest `main` commit

## Test Requirements
- [ ] Verify the branch `TC-9003` exists on the remote after push (e.g., `git ls-remote --heads origin TC-9003` returns a ref)

## Dependencies
- None
