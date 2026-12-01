# File 2 (modify): `migration/src/lib.rs`

Purpose: register the new migration so `Migrator::up` applies it after `m0001_initial`.

## Changes

1. Add the module declaration next to the existing one (alphabetical/numeric order):

```rust
mod m0001_initial;
mod m0002_drop_advisory_status;
```

2. Append the migration to the `vec![]` in `migrations()`, after `m0001_initial`
   (order matters — SeaORM applies migrations in vector order):

```rust
#[async_trait::async_trait]
impl MigratorTrait for Migrator {
    fn migrations() -> Vec<Box<dyn MigrationTrait>> {
        vec![
            Box::new(m0001_initial::Migration),
            Box::new(m0002_drop_advisory_status::Migration),
        ]
    }
}
```

No other changes. `pub use sea_orm_migration::prelude::*;` and the `Migrator` struct stay
as-is. Backward compatible: callers of `Migrator::migrations()/up()` (server startup,
test harness) are unaffected beyond running the extra migration.
