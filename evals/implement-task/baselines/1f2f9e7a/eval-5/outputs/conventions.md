# Conventions discovered (Step 4 sibling analysis)

Siblings analyzed: `migration/src/m0001_initial/mod.rs`, `migration/src/lib.rs`,
`entity/src/advisory.rs`, `tests/api/advisory.rs`, plus repo-level Key Conventions and
`CONVENTIONS.md` (repo root).

## Migration structure / naming
- One directory per migration: `migration/src/mNNNN_<snake_case_description>/mod.rs`,
  zero-padded 4-digit sequence → new one is `m0002_drop_advisory_status`.
- Each migration exposes `pub struct Migration` with `#[derive(DeriveMigrationName)]`
  (name derived from the module path).
- `#[async_trait::async_trait] impl MigrationTrait for Migration` with both `up` and
  `down` implemented — `down` must make rollback possible.
- Schema changes use `SchemaManager` builders (`manager.alter_table(Table::alter()...to_owned()).await`),
  not raw SQL.
- Table/column identifiers via a `#[derive(DeriveIden)] enum <Table> { Table, <Columns>... }`
  local to the migration; migrations do not import from `entity/` or other migrations.

## Registration
- `migration/src/lib.rs`: `mod mNNNN_...;` declarations plus `Box::new(mNNNN_...::Migration)`
  entries in `Migrator::migrations()` `vec![]`, in ascending sequence order.

## Imports / module organization
- `use sea_orm_migration::prelude::*;` as the single prelude import in migration files.
- Workspace crates: `migration`, `entity`, `common`, `modules/*`, `server`, `tests`.

## Error handling
- Migrations return `Result<(), DbErr>` and propagate the builder's future result directly.
- Application handlers use `Result<T, AppError>` with `.context()` (not applicable here).

## Entity
- SeaORM entities in `entity/src/<table>.rs`; `advisory` entity has no `status` field
  (uses `severity` enum) — prerequisite for dropping the column.

## Testing
- Integration tests in `tests/api/*.rs` against a real PostgreSQL test database.
- Assertion style: `assert_eq!(resp.status(), StatusCode::OK)`; `assert_eq!` value comparisons.
- Async tests (`#[tokio::test]`); individual test functions, no parameterized framework observed
  → do not introduce `rstest`.
- Skill overrides applied (recorded conflicts): every test gets a `///` doc comment and
  Given/When/Then comments; value-based assertions (exact column type/nullability, full
  model equality) rather than length/presence-only checks.

## CI / verification (from CONVENTIONS.md)
- Run the CI check commands listed there (expected: `cargo fmt --check`,
  `cargo clippy --all-targets -- -D warnings`, `cargo test`), then
  `cargo test -p <crate>` per modified crate resolved via `cargo metadata`.

## Branching / PR (workflow conventions)
- Task branch named after the Jira key (`TC-9205`), created from the Target Branch.
- Feature-branch workflow: Target Branch `TC-9005` → branch from and PR into `TC-9005`, not `main`.
- Conventional Commits with `Implements <JIRA-ID>` footer and `Assisted-by` trailer.

## Convention conflicts
- None between the task and sibling patterns. The Implementation Notes' builder call
  (`Table::alter().table(Advisory::Table).drop_column(Advisory::Status)`) matches m0001's style.
