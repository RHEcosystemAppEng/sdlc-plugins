# File 1 (create): `migration/src/m0002_drop_advisory_status/mod.rs`

Purpose: migration that drops the deprecated `status` column from the `advisory` table,
with a `down` that re-adds it as a nullable string. Follows the structure of
`migration/src/m0001_initial/mod.rs` (`DeriveMigrationName` struct + `#[async_trait] impl MigrationTrait`).

Preconditions verified in Step 4 before writing: `entity/src/advisory.rs` has no `status`
field / `Column::Status`; no references in `modules/fundamental/src/advisory/`,
`modules/ingestor/src/graph/advisory/`, `modules/search/`.

## Content

```rust
//! Drops the deprecated `status` column from the `advisory` table.
//!
//! The column was superseded by the `severity` enum field and is no longer read or
//! written by entity or service code.

use sea_orm_migration::prelude::*;

/// Migration that removes `advisory.status`; rollback re-adds it as a nullable string.
#[derive(DeriveMigrationName)]
pub struct Migration;

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    /// Drops the `status` column from the `advisory` table.
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        manager
            .alter_table(
                Table::alter()
                    .table(Advisory::Table)
                    .drop_column(Advisory::Status)
                    .to_owned(),
            )
            .await
    }

    /// Re-adds the `status` column as a nullable string so the migration can be rolled back.
    /// Previous values are not restored.
    async fn down(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        manager
            .alter_table(
                Table::alter()
                    .table(Advisory::Table)
                    .add_column(ColumnDef::new(Advisory::Status).string().null())
                    .to_owned(),
            )
            .await
    }
}

/// Identifiers for the `advisory` table columns touched by this migration.
///
/// Declared locally (not imported from `m0001_initial` or `entity`) so the migration
/// remains a self-contained snapshot of the schema at this point in history.
#[derive(DeriveIden)]
enum Advisory {
    Table,
    Status,
}

#[cfg(test)]
mod tests {
    use crate::Migrator;
    use sea_orm::{ConnectionTrait, DatabaseConnection, DbBackend, EntityTrait, Statement};
    use sea_orm_migration::MigratorTrait;

    /// Returns `(data_type, is_nullable)` for `advisory.<column>`, or `None` if absent.
    async fn advisory_column(db: &DatabaseConnection, column: &str) -> Option<(String, String)> {
        let row = db
            .query_one(Statement::from_sql_and_values(
                DbBackend::Postgres,
                "SELECT data_type, is_nullable FROM information_schema.columns \
                 WHERE table_name = 'advisory' AND column_name = $1",
                [column.into()],
            ))
            .await
            .expect("information_schema query");
        row.map(|r| {
            (
                r.try_get::<String>("", "data_type").unwrap(),
                r.try_get::<String>("", "is_nullable").unwrap(),
            )
        })
    }

    /// Verifies that applying all migrations removes the `status` column from `advisory`.
    #[tokio::test]
    async fn migration_up_drops_status_column() {
        // Given a fresh test database
        let db = test_db().await; // project test DB helper (same one used by sibling tests)

        // When all migrations are applied
        Migrator::up(&db, None).await.expect("migrate up");

        // Then the advisory table no longer has a status column
        assert_eq!(advisory_column(&db, "status").await, None);
    }

    /// Verifies that rolling back this migration re-adds `status` as a nullable string.
    #[tokio::test]
    async fn migration_down_readds_status_column_as_nullable_string() {
        // Given a database with all migrations applied
        let db = test_db().await;
        Migrator::up(&db, None).await.expect("migrate up");

        // When the latest migration (m0002) is rolled back
        Migrator::down(&db, Some(1)).await.expect("migrate down");

        // Then status exists again as a nullable varchar
        assert_eq!(
            advisory_column(&db, "status").await,
            Some(("character varying".to_string(), "YES".to_string()))
        );
    }

    /// Verifies that advisory entity queries still work after the column is dropped.
    #[tokio::test]
    async fn advisory_queries_work_after_status_drop() {
        // Given a migrated database with one advisory inserted via the entity
        let db = test_db().await;
        Migrator::up(&db, None).await.expect("migrate up");
        let inserted = insert_test_advisory(&db).await; // uses entity::advisory::ActiveModel

        // When querying advisories through the entity
        let found = entity::advisory::Entity::find_by_id(inserted.id)
            .one(&db)
            .await
            .expect("query advisory");

        // Then the inserted advisory is returned with its values intact
        assert_eq!(found, Some(inserted));
    }
}
```

Notes:
- `test_db()` / `insert_test_advisory()` are placeholders for the project's existing test
  DB bootstrap (the one `tests/api/` uses). If the harness is only reachable from the
  `tests` crate, these tests move to a new file there — that is outside Files to Create
  and would be FLAGGED for user approval in Step 9 check 1. Likewise any dev-dependency
  added to `migration/Cargo.toml` (`tokio`, `entity`) would be flagged.
- Existing `tests/api/advisory.rs` is run unchanged to confirm advisory endpoints still work.
- Assertions are value-based (exact column type/nullability, full model equality), per skill guidance.
