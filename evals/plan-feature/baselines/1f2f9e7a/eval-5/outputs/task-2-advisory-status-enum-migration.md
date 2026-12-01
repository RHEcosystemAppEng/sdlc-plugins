# Task 2 — Add reversible migration converting advisory_status lookup table to advisory_status_enum column

**Summary:** TC-9005: Migration — replace advisory.status_id / advisory_status table with advisory_status_enum column
**Issue type:** Task
**Parent (Epic):** Epic 1 — TC-9005: Schema migration and entity model
**Labels:** ai-generated-jira
**Priority:** High (inherited from TC-9005)
**Fix Versions:** RHTPA 2.0.0 (inherited from TC-9005; fixVersion scope = both)

---

## Repository
trustify-backend

## Target Branch
TC-9005

## Description
Add a new SeaORM migration that replaces the `advisory_status` lookup table with a PostgreSQL enum column on `advisory`. The migration must be atomic and reversible. It does the following:

1. Creates the PostgreSQL enum type `advisory_status_enum` with values `New`, `Analyzing`, `Fixed`, `Rejected`.
2. Adds a `status advisory_status_enum` column to `advisory`.
3. Backfills `advisory.status` from the existing `advisory.status_id` → `advisory_status(id)` join, in the same migration.
4. Makes `advisory.status` `NOT NULL` once the backfill completes.
5. Drops the `advisory.status_id` foreign key constraint and column.
6. Drops the `advisory_status` lookup table.

The `down()` migration reverses every step. It recreates `advisory_status` and re-seeds the four rows, re-adds `advisory.status_id` with its FK, backfills from the enum column, drops `advisory.status`, and drops the `advisory_status_enum` type.

This task delivers the "Create PostgreSQL enum type", "Add status enum column … populated from the existing status_id join", "Drop status_id foreign key column", and "Drop advisory_status lookup table" requirements of TC-9005.

## Files to Modify
- `migration/src/lib.rs` — register the new migration module in the `Migrator` migrations list, after `m0001_initial`

## Files to Create
- `migration/src/m0002_advisory_status_enum/mod.rs` — new migration implementing `up()` (enum creation, column add, backfill, NOT NULL, drop FK column, drop lookup table) and `down()` (full reversal)

## Implementation Notes
- **Follow the existing migration layout:** `migration/src/m0001_initial/mod.rs` is the only existing migration and sets the pattern: a directory per migration named `m<NNNN>_<slug>/mod.rs`, registered in `migration/src/lib.rs`. Use the next sequence number (`m0002`). Before writing the migration, read `m0001_initial/mod.rs` to find how `advisory_status` and `advisory.status_id` were originally defined (table name, PK type, FK constraint name, seed rows) so that `down()` recreates them exactly.
- **Do not edit `m0001_initial`.** Migrations that have already been applied must not change. The "remove migration history" goal is handled as an open question in the impact map and is not part of this task.
- **Atomicity (fail-closed):** PostgreSQL supports transactional DDL. Run all `up()` steps in one transaction so that any failure rolls back the whole migration. Never leave a state where the enum column exists but the lookup table is already dropped, or the reverse. If the SeaORM migrator runs the migration in a transaction automatically, rely on that and say so in a code comment. Otherwise, open a transaction explicitly through `manager.get_connection().begin()` / `SchemaManager`. Note that `ALTER TYPE ... ADD VALUE` cannot run inside a transaction, but `CREATE TYPE ... AS ENUM (...)` can. Create the type with all four values at once.
- **Backfill fail-closed guard:** a backfill can "succeed" silently with an incomplete result, so guard against both cases below:
  - an advisory with `status_id IS NULL`, and
  - an `advisory_status` row whose name is not one of the four enum labels (the cast `advisory_status.name::advisory_status_enum` would error, which is fine, but a `CASE ... ELSE NULL` mapping would silently produce NULLs).
  Use a direct cast or an explicit mapping, then run `ALTER COLUMN status SET NOT NULL` before dropping `status_id`. If any row is still NULL, the migration fails and rolls back instead of dropping data. Never default unmapped rows to `New`.
- **Zero downtime:** adding a nullable column and running a single `UPDATE ... FROM advisory_status` is safe while traffic is served. The `UPDATE` holds row locks for the duration of the statement. The impact map flags that this needs testing against a production-sized dataset. Avoid `ALTER TABLE ... ALTER COLUMN TYPE` rewrites. Use add-column + backfill + drop-column as described.
- **Enum value casing:** use exactly `New`, `Analyzing`, `Fixed`, `Rejected`. The API response must keep returning the same strings (Feature: "No user-facing API changes — the response shape remains identical"), and Task 3's `DeriveActiveEnum` `string_value`s must match these labels.
- **Index:** if `m0001_initial` defines an index on `advisory.status_id` (used by the status filter in UC-1), create an equivalent index on `advisory.status` in `up()` and recreate the original in `down()`. That keeps the p95 latency goal achievable.
- Per CONVENTIONS.md §Error handling: propagate failures with `?` and `.context()` instead of `unwrap()`, so that a failed step aborts the transaction. Applies: task modifies `migration/src/m0002_advisory_status_enum/mod.rs` matching the convention's Rust (`.rs`) source file scope.
- Constraints (docs/constraints.md):
  - §1.4/§5.1: keep changes to the files listed above.
  - §2.1–2.3: Conventional Commits, `Implements TC-<task-key>` footer, and an `Assisted-by:` trailer.
  - §3.3/§3.4: open the PR with `--base TC-9005`. The feature branch is named after the feature ID.
  - §5.2: inspect `m0001_initial` before writing the migration.
  - §5.4: reuse SeaORM `SchemaManager` / `Type::create()` helpers instead of hand-rolled SQL where they exist.

## Reuse Candidates
- `migration/src/m0001_initial/mod.rs` — original definition of `advisory_status` and `advisory.status_id`. It is the source of truth for the `down()` recreation and the existing migration code style.
- `migration/src/lib.rs::Migrator` — migration registration list to extend.

## Acceptance Criteria
- [ ] PostgreSQL enum type `advisory_status_enum` exists with exactly the values `New`, `Analyzing`, `Fixed`, `Rejected` after `up()`
- [ ] `advisory.status` column of type `advisory_status_enum` exists and is `NOT NULL` after `up()`
- [ ] Every pre-existing advisory row has `status` equal to the name of its former `advisory_status` row (backfill is lossless)
- [ ] `advisory.status_id` column and its FK constraint no longer exist after `up()`
- [ ] `advisory_status` table no longer exists after `up()`
- [ ] All `up()` steps execute in a single transaction. A failure at any step (for example, an injected failure after the backfill) leaves the schema unchanged: no enum column, lookup table still present
- [ ] The migration fails and rolls back (non-zero exit / error) instead of completing when any advisory row cannot be mapped to an enum value (NULL `status_id` or unknown status name). It never silently defaults or drops such rows
- [ ] `down()` fully restores the original schema (`advisory_status` table with its four rows, `advisory.status_id` FK column backfilled from `status`) and drops `advisory_status_enum`
- [ ] Any index on `advisory.status_id` has an equivalent on `advisory.status`

## Test Requirements
- [ ] Migration test: apply `m0001_initial` and seed advisories with each of the four statuses. Apply `m0002`, then assert that the enum type, the column, NOT NULL, the backfilled values, and the dropped `status_id`/`advisory_status` are as expected
- [ ] Round-trip test: `up()` then `down()` restores the original schema and data (status_id values map back to the same status names). `up()` again succeeds
- [ ] Fail-closed test: seed an advisory with `status_id` NULL (or an `advisory_status` row with an unmapped name), run `up()`, and assert that the migration returns an error AND the schema is unchanged (lookup table still exists, no `status` column, no `advisory_status_enum` type)
- [ ] Atomicity test: force a failure part-way through `up()` and assert full rollback (no partial state)

## Verification Commands
- `cargo test -p migration` — all migration tests pass
- `cargo run -p migration -- up` followed by `cargo run -p migration -- down` against a scratch PostgreSQL database — both complete without error

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9005 from main
