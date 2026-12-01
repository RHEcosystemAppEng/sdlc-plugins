# Implementation Plan — TC-9209

**Summary:** Re-process all SPDX SBOMs to extract package supplier information
**Repository:** trustify-backend (Serena instance: `serena_backend`)
**Target Branch:** `main`
**Mode:** default (no Target PR, no Bookend Type). Create branch `TC-9209` from `main`, open a PR against `main`.

> Eval note: no files were modified and no external tools were called (Jira, git, Serena).
> The steps below describe what the skill would do.

---

## Step 0: Project configuration check

The mock CLAUDE.md has all three required sections:
- Repository Registry: `trustify-backend | Rust backend service | serena_backend | ./`
- Jira Configuration: Project key TC, Cloud ID, Feature issue type ID 10142, PR field `customfield_10875`, GitHub Issue field `customfield_10747`
- Code Intelligence: `mcp__<serena-instance>__<tool>` convention, `serena_backend` (rust-analyzer)

Result: PASS. Continue.

## Steps 1 to 3: Jira (simulated)

- Step 1: parse the description. Every required section is present: Repository, Target Branch, Description, Files to Modify, Files to Create, API Changes (none), Implementation Notes, Acceptance Criteria, Test Requirements, Dependencies. There is no Target PR and no Bookend Type, so the mode is **default**. The GitHub Issue field (`customfield_10747`) would be read and, if it has a value, used for a `Closes` line in the PR.
- Step 1.5: fetch comments, find the `[sdlc-workflow] Description digest:` comment, and compare digests with `scripts/sha256-digest.py`. If no digest comment exists, log a warning and continue.
- Step 2: dependencies are "None", so nothing to verify.
- Step 3: run `jira.user_info()`, assign the issue to the current user, then transition it to In Progress.

## Step 4: Understand the code (planned Serena calls)

- `mcp__serena_backend__get_symbols_overview("modules/ingestor/src/graph/sbom/mod.rs")`, then `find_symbol("suppliers", include_body=true)` to confirm the signature and SPDX extraction logic.
- `mcp__serena_backend__find_referencing_symbols("suppliers")` to confirm that only adding `pub` keeps existing callers compatible. It does: no signature change.
- `find_symbol` on `migration/src/m0001_initial/mod.rs` (the `Migration` struct, `MigrationName`, `MigrationTrait::up/down`) and on `migration/src/lib.rs` (the `Migrator::migrations()` vector).
- Read `entity/src/sbom.rs` to confirm the `labels: Json` (jsonb) column. Read `entity/src/sbom_package.rs` for the supplier column and the composite key (`sbom_id`, package id).
- Find `SourceDocument::find_by_sbom_id` (`search_for_pattern "find_by_sbom_id"`) for its return type, which should be raw bytes.
- `search_for_pattern "labels"` / `"->>'type'"` to look for existing helpers that filter SBOMs by document type, so they can be reused (Step 6 Reuse rule).
- Read `migration/Cargo.toml` to confirm it depends on `trustify-module-ingestor`.
- Read `CONVENTIONS.md` at the repo root for conventions and the list of CI check commands (used in Step 9 check 14).
- Sibling conventions: errors use `Result<T, AppError>` with `.context()` in modules, and `DbErr` in migrations (follow `m0001_initial`). Naming is `verb_noun`. Tests follow the existing integration test style with value-based assertions.

## Step 5: Branch

```
git checkout main && git pull && git checkout -b TC-9209
```

## Step 6: Changes

### File to modify: `modules/ingestor/src/graph/sbom/mod.rs`

- Change `fn suppliers(...)` to `pub fn suppliers(...)`. No change to the signature or body.
- Add a `///` doc comment, for example: `/// Extracts supplier names from an SPDX package entry. Public so data migrations (m0042_backfill_suppliers) can reuse the ingestion logic.`
- If `graph::sbom` is not reachable from the crate root, check that `lib.rs` / `graph/mod.rs` already use `pub mod`. If a re-export is needed, that is an out-of-scope edit and gets flagged in Step 9 check 1.

### File to create: `migration/src/m0042_backfill_suppliers/mod.rs`

Follow the `m0001_initial` structure:

```rust
use sea_orm_migration::prelude::*;
use sea_orm::{ConnectionTrait, DbBackend, EntityTrait, QueryFilter, Statement, ...};
use trustify_module_ingestor::graph::sbom::suppliers;

/// Backfills `sbom_package` supplier values by re-parsing SPDX SBOM source documents.
#[derive(DeriveMigrationName)]
pub struct Migration;

#[async_trait::async_trait]
impl MigrationTrait for Migration {
    /// Re-processes only SPDX SBOMs (labels->>'type' = 'spdx'), filling in supplier info.
    async fn up(&self, manager: &SchemaManager) -> Result<(), DbErr> {
        let db = manager.get_connection();
        // Query scope: only SPDX SBOMs. CycloneDX already has suppliers populated at
        // ingestion and makes up most rows (hundreds of thousands), so the filter is
        // applied in SQL, not in Rust after loading.
        let spdx_ids = sbom::Entity::find()
            .select_only()
            .column(sbom::Column::SbomId)
            .filter(Expr::cust("labels->>'type' = 'spdx'"))
            .into_tuple::<Uuid>()
            .all(db).await?;
        for sbom_id in spdx_ids {
            let Some(doc) = SourceDocument::find_by_sbom_id(sbom_id, db).await? else { continue };
            let spdx = parse_spdx(&doc.data)?;          // re-parse the raw bytes
            for pkg in spdx.packages.iter() {
                let supplier = suppliers(pkg);           // reused ingestor logic
                // UPDATE sbom_package SET supplier = $1
                //  WHERE sbom_id = $2 AND <package key> = $3 AND supplier IS NULL
            }
        }
        Ok(())
    }

    /// No-op: supplier data is additive and recomputable. Optionally null it out for SPDX rows.
    async fn down(&self, _manager: &SchemaManager) -> Result<(), DbErr> { Ok(()) }
}
```

#### How the migration queries the database

1. **Select SPDX SBOM IDs only.** Filter on the jsonb `labels` column in the database:
   ```sql
   SELECT sbom_id FROM sbom WHERE labels->>'type' = 'spdx';
   ```
   In SeaORM this is `Expr::cust("labels->>'type' = 'spdx'")`, or `Expr::cust_with_values("labels->>'type' = $1", ["spdx"])`. Equivalent forms are `labels @> '{"type":"spdx"}'`, which can use a GIN index on `labels` if one exists, or `labels->>'type'`, which can use an expression index. Only IDs are selected, so no SBOM rows are loaded in full.
2. **Do not use `sbom::Entity::find().all()` with a Rust-side filter.** That would read hundreds of thousands of CycloneDX rows only to throw them away, which breaks the "CycloneDX not loaded" acceptance criterion and the I/O guidance in Implementation Notes.
3. **Fetch source bytes per SPDX SBOM** with `SourceDocument::find_by_sbom_id(id)`. Only SPDX documents are read from `source_document`.
4. **Bound memory.** Process IDs in batches (for example, paginate the ID query 1000 at a time, or stream it) instead of holding every parsed document in memory.
5. **Targeted updates.** `UPDATE sbom_package SET supplier = ? WHERE sbom_id = ? AND <package key> = ?`. This only touches rows that belong to SPDX SBOMs. Adding `AND supplier IS NULL` keeps the migration idempotent if it is re-run. Updates for one SBOM can be grouped in a single transaction.
6. **Missing source documents.** Skip and log (`log::warn!`) rather than failing the whole migration.

### Registration (out of scope, flagged)

`migration/src/lib.rs` must add `mod m0042_backfill_suppliers;` and `Box::new(m0042_backfill_suppliers::Migration)` to `Migrator::migrations()`. Without this the migration never runs. The file is **not** listed in Files to Modify, so Step 9 check 1 (scope containment) flags it and asks for user approval before commit.

## Step 7: Tests

Both Test Requirements are covered. Each test gets a `///` doc comment and Given/When/Then comments.

1. `/// Verifies the migration populates supplier information for SPDX SBOM packages.`
   `test_backfill_suppliers_populates_spdx`
   - Given: an SPDX SBOM (`labels = {"type":"spdx"}`) is ingested, its source document has package suppliers, and the `sbom_package.supplier` values are set to NULL.
   - When: `Migration.up()` runs.
   - Then: `assert_eq!` on the actual supplier value for each package (for example `Some("Organization: Red Hat")`), not only a count.
2. `/// Verifies CycloneDX SBOMs are neither loaded nor modified by the migration.`
   `test_backfill_suppliers_skips_cyclonedx`
   - Given: a CycloneDX SBOM with known supplier values, plus a CycloneDX SBOM with NULL suppliers as a sentinel.
   - When: `Migration.up()` runs.
   - Then: the CycloneDX `sbom_package` rows are unchanged (`assert_eq!` before and after), and the NULL sentinel stays NULL. This shows the rows were never processed.

The two tests have different setups and assertions, so they are separate tests, not parameterized (Meszaros heuristic). Location: a `#[cfg(test)] mod tests` block inside `migration/src/m0042_backfill_suppliers/mod.rs`, which stays inside the listed files. If the project's convention is integration tests under `tests/`, a new test file there is flagged for scope approval.

Run `cargo test -p <crate>` for the migration crate and the ingestor crate. Resolve the crate names with `cargo metadata --no-deps --format-version 1`.

## Step 8: Acceptance criteria

| Criterion | How it is met |
|---|---|
| Re-processes all SPDX SBOMs and populates supplier | ID query `labels->>'type'='spdx'`, then parse, `suppliers()`, and UPDATE |
| CycloneDX not loaded or processed | SQL-level filter; CycloneDX rows never leave the DB; test 2 |
| `suppliers()` made public | `pub fn suppliers` in the ingestor |
| Follows `m0001_initial` pattern | `DeriveMigrationName` + `MigrationTrait::up/down`, registered in `lib.rs` |

## Step 9: Self-verification (planned results)

| # | Check | Result |
|---|---|---|
| 1 | Scope containment | FLAGGED `migration/src/lib.rs` (migration registration). Needs user approval. |
| 2 | Untracked files | PASS (the new module dir is the listed file) |
| 3 | Sensitive patterns | PASS |
| 5 | Duplication | PASS: reuses `suppliers()` and `SourceDocument::find_by_sbom_id`; no new extraction logic |
| 10 | Cross-section references | PASS: paths consistent across sections |
| 11 | Data-flow trace | PASS: source_document bytes, SPDX parse, `suppliers()`, `sbom_package.supplier` UPDATE |
| 12 | Query scope | PASS: the batch query filters to SPDX at the DB level (see `query-scope.md`) |
| 13 | Contract & sibling parity | Contract: `MigrationTrait` up/down are implemented. Sibling: matches `m0001_initial`. Cross-module entity: `sbom_package` is written by the ingestor too, so use the same column semantics and wrap per-SBOM updates in a transaction. Caller-site: `suppliers()` is called the same way the ingestor calls it. |
| 14 | CI checks | Run the commands from `CONVENTIONS.md`, or fall back to `cargo fmt --check`, `cargo clippy`, `cargo check` |
| 15 | Module tests (Rust) | `cargo test -p` for the migration and ingestor crates |

## Steps 10 and 11: Commit, PR, Jira

```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(migration): backfill SPDX package suppliers

Re-parses SPDX SBOM source documents (filtered via labels->>'type' = 'spdx')
and populates sbom_package supplier values. Makes ingestor suppliers() public
for reuse.

Implements TC-9209"
```

- PR against `main`. The body includes `Implements [TC-9209](<webUrl>)` and a `Closes` line if a GitHub issue is linked. It also states the choice to export rather than inline `suppliers()`.
- Jira: set `customfield_10875` to the PR URL (ADF inlineCard), add a comment with a summary, deviations (the `lib.rs` registration), and the `implement-task` footnote, then transition to In Review.
