# Task 7 — Merge feature branch TC-9005 to main

**Summary:** Merge feature branch TC-9005 to main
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
merge-branch

## Description
Create a PR to merge feature branch `TC-9005` into `main`. The PR description should summarize all changes made across the feature's tasks:

- Task 2 — reversible, single-transaction migration `m0002_advisory_status_enum`:
  - creates `advisory_status_enum`
  - adds and backfills `advisory.status`
  - drops `advisory.status_id` and the `advisory_status` table
- Task 3 — SeaORM `AdvisoryStatus` active enum on `entity/src/advisory.rs`; the `advisory_status` entity is removed
- Task 4 — advisory service, endpoints, and search read `advisory.status` directly (no join); the API response shape is unchanged; an invalid status filter returns 400
- Task 5 — the ingestion pipeline writes enum values directly and fails closed on unknown statuses
- Task 6 — internal architecture docs updated

The changes are merged as one unit because merging the migration without the code changes (or the reverse) would break all advisory queries on `main`.

## Acceptance Criteria
- [ ] A PR from `TC-9005` to `main` is open and ready for review
- [ ] The PR description summarizes the changes from Tasks 2–6 and links each task's Jira key

## Test Requirements
- [ ] Verify all intermediate task PRs (Tasks 2, 3, 4, 5, 6) have been merged into the `TC-9005` feature branch before creating the merge PR
- [ ] Verify that CI on the `TC-9005` branch (build plus the full test suite, including the migration up/down tests) is green before opening the PR

## Dependencies
- Depends on: Task 2 — Migration
- Depends on: Task 3 — Entity
- Depends on: Task 4 — Queries
- Depends on: Task 5 — Ingestion
- Depends on: Task 6 — Docs
