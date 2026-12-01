# Task 1 — Create feature branch TC-9005 from main

**Summary:** Create feature branch TC-9005 from main
**Issue type:** Task
**Parent (Epic):** Epic 3 — TC-9005: Delivery coordination and documentation
**Labels:** ai-generated-jira
**Priority:** High (inherited from TC-9005)
**Fix Versions:** RHTPA 2.0.0 (inherited from TC-9005; fixVersion scope = both)

---

## Repository
trustify-backend

## Target Branch
main

## Bookend Type
create-branch

## Description
Create and push the feature branch `TC-9005` from the latest `main`. All subsequent implementation tasks will target this branch.

TC-9005 (Drop status table and migrate to enum column) runs in `feature-branch` mode. The schema migration, the SeaORM entity change, the advisory query/endpoint updates, and the ingestion pipeline update all have to land on `main` at the same time. If only part of the work were merged, `main` would break: queries would join a table that no longer exists, or code would reference a `status` column that does not exist yet. This branch collects all intermediate task PRs until the merge bookend (Task 7) opens a single PR to `main`.

## Acceptance Criteria
- [ ] The feature branch `TC-9005` exists and is pushed to the remote
- [ ] The branch is created from the latest `main` HEAD at the time of creation

## Test Requirements
- [ ] Verify the branch exists on the remote after push (e.g., `git ls-remote --heads origin TC-9005` returns one ref)

## Dependencies
- None (this is the first task; Tasks 2, 3, 4, 5 depend on it directly)
