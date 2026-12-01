# Sub-task 1 (would be created under TC-9103)

- **Issue Type:** Sub-task
- **Parent:** TC-9103
- **Summary:** Wrap SBOM soft-delete cascade updates in a single database transaction
- **Labels:** `ai-generated-jira`, `review-feedback`
- **Link:** this sub-task **Blocks** TC-9103

---

## Repository
trustify-backend

## Target Branch
main

## Description
`SbomService::soft_delete` currently runs three separate UPDATE statements against `self.db`: on `sbom`, `sbom_package`, and `sbom_advisory`. If a later statement fails (for example the `sbom_advisory` update) after an earlier one has committed, the database is left inconsistent: the SBOM is marked deleted but some related join-table rows are not. All three updates must run in one database transaction so the soft-delete cascade is atomic. Either every row gets the same `deleted_at` timestamp, or none do.

## Files to Modify
- `modules/fundamental/src/sbom/service/sbom.rs` — run the three `update_many()` calls in `soft_delete` inside a single transaction, executing each against the transaction handle instead of `self.db`

## Implementation Notes
- In `SbomService::soft_delete(&self, id: i64)` (`modules/fundamental/src/sbom/service/sbom.rs`), open a transaction on `self.db`, as the reviewer suggested: `self.db.transaction(|txn| { ... })`. SeaORM's `TransactionTrait::begin()` / `commit()` also works.
- Run the three existing statements against `txn` in the same order: `sbom::Entity::update_many()`, `sbom_package::Entity::update_many()`, `sbom_advisory::Entity::update_many()`. Replace each `.exec(&self.db)` with `.exec(txn)`.
- Compute the `chrono::Utc::now()` timestamp once, before the transaction, and use the same value for all three updates. The current code already does this. Keep it.
- Any error inside the transaction must roll it back and be propagated (`?`), so the endpoint `delete_sbom` in `modules/fundamental/src/sbom/endpoints/mod.rs` still maps failures through its existing `.context("Failed to soft-delete SBOM")?`.
- Do not change the `soft_delete` signature (`pub async fn soft_delete(&self, id: i64) -> Result<()>`). The endpoint handler calls it.
- Follow the project's error-handling convention: `Result<T, AppError>` at handlers, `.context()` wrapping.

## Reuse Candidates
- `modules/fundamental/src/sbom/service/sbom.rs::SbomService::soft_delete` — the existing method to wrap; its three update statements are reused as-is
- `modules/fundamental/src/sbom/endpoints/mod.rs::delete_sbom` — caller; no change expected

## Acceptance Criteria
- [ ] `SbomService::soft_delete` runs the `sbom`, `sbom_package`, and `sbom_advisory` updates inside a single database transaction
- [ ] If any of the three updates fails, none of the `deleted_at` changes are persisted (the transaction rolls back)
- [ ] On success, all three tables get the same `deleted_at` timestamp for the given SBOM
- [ ] `DELETE /api/v2/sbom/{id}` behavior is unchanged: 204 on success, 404 if not found, 409 if already deleted

## Test Requirements
- [ ] Extend `tests/api/sbom_delete.rs::test_delete_sbom_cascades_to_join_tables` (or add a sibling test) to assert that both the related `sbom_package` and `sbom_advisory` rows have `deleted_at` set, with the same timestamp as the SBOM
- [ ] Keep the existing tests in `tests/api/sbom_delete.rs` passing (204, 404, 409, include_deleted)
- [ ] New or changed test functions have `///` doc comments, matching the existing tests in `tests/api/sbom_delete.rs`

## Review Context
- **PR:** https://github.com/trustify/trustify-backend/pull/744
- **Reviewer:** reviewer-a (review 20001, CHANGES_REQUESTED)
- **Comment ID:** 30001
- **File/Line:** `modules/fundamental/src/sbom/service/sbom.rs`, line 60
- **Original comment:**
  > The `soft_delete` method should run all three UPDATE statements inside a single database transaction. If the sbom_advisory update fails after sbom_package succeeds, you'll have inconsistent state. Wrap the three operations in `self.db.transaction(|txn| { ... })` and use `txn` instead of `self.db` for each exec call.

## Target PR
https://github.com/trustify/trustify-backend/pull/744
