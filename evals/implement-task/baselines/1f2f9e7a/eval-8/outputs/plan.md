# Implementation Plan — TC-9206: Add SBOM supplier extraction to data migration

## Step 0 – Project Configuration validation

The mock CLAUDE.md has `# Project Configuration` with:
- Repository Registry: `trustify-backend`, Serena instance `serena_backend`, path `./`
- Jira Configuration: project key TC, Cloud ID, and Feature issue type ID 10142
- Code Intelligence: the `mcp__<serena-instance>__<tool>` naming convention, and
  `serena_backend` using rust-analyzer

Result: **PASS**. Execution continues.

## Step 1 – Parsed task / mode

| Field | Value |
|---|---|
| Repository | trustify-backend |
| Target Branch | `main` |
| Target PR | none |
| Bookend Type | none |
| **Mode** | **default**: branch `TC-9206` from `main`, open a PR to `main`, then Jira → In Review |
| Dependencies | None (Step 2 has nothing to check) |

All required sections are present. Jira operations in Steps 1, 1.5, 3, and 11 (fetch,
digest check, assign, transition, PR field `customfield_10875`, comment) are simulated
for this eval and not executed.

## Step 4 – Understand the code (planned Serena calls on `serena_backend`)

1. `get_symbols_overview` on `modules/ingestor/src/graph/sbom/mod.rs` to find
   `describing_packages`, `suppliers`, `Sbom`, `PackageRef`, `SupplierInfo`.
2. `find_symbol(include_body=true)` on `describing_packages` and `suppliers` to confirm
   their signatures match the Implementation Notes.
3. `find_referencing_symbols` on both functions to list the current in-crate callers.
   Changing only visibility should not break them.
4. `get_symbols_overview` on `modules/ingestor/src/lib.rs` and `graph/mod.rs` to check
   that `graph` and `graph::sbom` are `pub mod`. If not, the new `pub fn` cannot be
   reached from outside the crate.
5. Read `migration/Cargo.toml` to confirm the
   `trustify-module-ingestor = { path = "../modules/ingestor" }` dependency.
6. Read `migration/src/lib.rs` and `migration/src/m0001_initial/mod.rs` as the sibling
   migration, to learn the conventions: the `MigrationTrait` impl, the `Migration`
   struct, `DeriveMigrationName`, and error type (`DbErr`).
7. `search_for_pattern` for `sbom_supplier` and `SupplierInfo` in `entity/` and
   `migration/` to find any existing table, entity, or supplier helpers (for reuse).
8. Read `CONVENTIONS.md` at the repo root and record its CI check commands for Step 9.
9. Find related docs: `README.md`, `docs/architecture.md`.

### Discrepancies found from the repo structure (flag to the user in Step 4)

- **`migration/src/m0002_supplier/mod.rs` does not exist** in the repository tree (only
  `m0001_initial/` exists), yet the task lists it under *Files to Modify*. If Step 4
  confirms it is missing, I would treat it as a file to create and tell the user.
- **No `sbom_supplier` entity or table** appears in `entity/src/`. If the m0002
  migration doesn't create the table yet, the migration must create it (schema step)
  before populating it. Adding an `entity/src/sbom_supplier.rs` would be outside scope
  and needs user approval.
- **Migration registration**: a new `m0002_supplier` module has to be declared and added
  to the `Migrator::migrations()` list in `migration/src/lib.rs`. That file is not in
  the listed scope. If it isn't already registered, I flag it for approval (Step 9
  check 1). I don't add it silently.

### Expected conventions (from siblings; to be confirmed)

- Migration: `#[derive(DeriveMigrationName)] pub struct Migration;` and
  `#[async_trait] impl MigrationTrait` with `up`/`down` returning `Result<(), DbErr>`.
- Naming: `verb_noun` snake_case functions.
- Errors: `Result<T, E>` propagated with `?`. No `unwrap()` in production code.
- Tests: `#[tokio::test]` / `#[test]`, `assert_eq!` on values.

## Step 5 – Branch

`git checkout main && git pull && git checkout -b TC-9206` (simulated).

## Step 6 – Changes per file

### 1. `modules/ingestor/src/graph/sbom/mod.rs` (modify)

- `fn describing_packages(sbom: &Sbom) -> Vec<PackageRef>` →
  `pub fn describing_packages(sbom: &Sbom) -> Vec<PackageRef>`
- `fn suppliers(sbom: &Sbom) -> Vec<SupplierInfo>` →
  `pub fn suppliers(sbom: &Sbom) -> Vec<SupplierInfo>`
- Add `///` doc comments, for example:
  - `/// Returns the packages that this SBOM declares it describes (its top-level subjects).`
  - `/// Extracts supplier information from the SBOM's metadata; returns an empty vec when none is declared.`
- No change to the function bodies or signatures. Behavior inside the ingestor stays
  the same.
- If `PackageRef` or `SupplierInfo` are private, they must become `pub` too, so the
  public signature doesn't leak private types. These types are in the same file, so this
  stays in scope.

### 2. `migration/src/m0002_supplier/mod.rs` (modify, or create if missing; see discrepancy above)

- `use trustify_module_ingestor::graph::sbom::{describing_packages, suppliers};`
  (or a crate-root re-export, if Step 4 shows `graph` is private).
- Follow the `m0001_initial` structure: `Migration` struct + `MigrationTrait`.
- `up()`:
  1. Make sure the `sbom_supplier` table exists (create it with
     `manager.create_table(...)` if this migration owns the schema). Columns:
     `id`, `sbom_id` (FK → `sbom.id`, on delete cascade), supplier name/identity fields
     from `SupplierInfo`.
  2. Iterate over **all** ingested SBOMs, as the Acceptance Criterion requires. Page
     through in batches, not one unbounded load, to limit memory use. Query scope
     (check 12): the task targets *all* SBOMs, so there is no narrower filter. Record
     that in a code comment.
  3. For each SBOM, load or parse the stored document into the ingestor's `Sbom` type,
     call `describing_packages(&sbom)` and `suppliers(&sbom)`, and insert one
     `sbom_supplier` row per supplier, linked to the SBOM.
  4. Guard against missing data: `suppliers()` returning an empty vec inserts nothing.
     An SBOM whose document can't be parsed is logged and skipped (or returns `DbErr`,
     whichever the sibling migration does).
  5. Use idempotent inserts (`ON CONFLICT DO NOTHING`, matching how the ingestor writes
     shared entities; see check 13) so a re-run doesn't duplicate rows.
- Split the pure step "SBOM → rows" into a small private helper, e.g.
  `fn supplier_rows(sbom_id: Uuid, sbom: &Sbom) -> Vec<sbom_supplier::ActiveModel>` (or a
  plain struct), so unit tests can cover it without a database. The helper only maps the
  output of the imported `suppliers()`. It does **not** re-implement any extraction.
- `down()`: drop the `sbom_supplier` table if this migration created it, otherwise
  delete the rows it inserted.
- Add `#[cfg(test)] mod test;` at the bottom to wire in the new test file.
- Add `///` doc comments on the new struct and functions.

### 3. `migration/src/m0002_supplier/test.rs` (create)

Unit tests (`use super::*;`), each with a `///` doc comment and Given/When/Then sections:

```rust
/// Verifies that suppliers declared in a sample SBOM are mapped to sbom_supplier rows.
#[test]
fn extracts_suppliers_from_sample_sbom() {
    // Given a sample SBOM declaring two suppliers
    // When mapping it to supplier rows
    // Then the rows contain exactly those suppliers (assert_eq! on names/sbom_id, not just len)
}

/// Verifies that an SBOM without supplier metadata produces no supplier rows.
#[test]
fn sbom_without_suppliers_produces_no_records() {
    // Given an SBOM with no supplier metadata
    // When mapping it to supplier rows
    // Then the result is empty
    assert_eq!(rows, vec![]);
}
```

- The assertions check values: the expected supplier names and SBOM IDs, compared with
  `assert_eq!` against an expected vec, not only a length check.
- The two cases have different setup and assertions, so they are separate tests, not
  parameterized.
- If the sibling migration has a DB-backed test harness, add one integration-style test
  that runs `up()` on a seeded test DB and checks the `sbom_supplier` contents. This
  covers the AC "table is populated correctly".

## Step 7/8 – Tests and acceptance criteria

| Acceptance Criterion | How it is satisfied |
|---|---|
| Migration extracts suppliers from all ingested SBOMs | `up()` pages through every row of `sbom` and calls `suppliers()` for each |
| Extraction reuses existing ingestor logic | `describing_packages`/`suppliers` made `pub` and imported. No copied logic (see reuse-decision.md) |
| `sbom_supplier` table populated correctly | One row per supplier, linked by `sbom_id`, with idempotent insert. Covered by the tests |

## Step 9 – Self-verification (planned)

| # | Check | Expected result |
|---|---|---|
| 1 | Scope containment | In scope: the 3 listed files. Possible flags: `migration/src/lib.rs` (register m0002), `modules/ingestor/src/lib.rs` or `graph/mod.rs` (if a re-export or `pub mod` is needed), `entity/src/sbom_supplier.rs` (if an entity is needed). Each needs user approval before commit |
| 2 | Untracked files | `test.rs` (and `mod.rs` if created) are referenced via `mod`, so stage them |
| 3 | Sensitive patterns | Run on `git diff HEAD` and `git diff --cached` |
| 5 | Duplication | Grep the migration crate for supplier or describing-package parsing. Expect PASS: there is no re-implementation, only imports |
| 6 | Documentation currency | The ingestor public API grew by 2 functions. Check README/architecture docs; no update expected |
| 10 | Cross-section references | `graph/sbom/mod.rs` path is the same in Files to Modify and Implementation Notes. FLAG: `m0002_supplier/mod.rs` is listed as modify but doesn't exist |
| 11 | Data-flow trace | stored SBOM → parse to `Sbom` → `suppliers()` → rows → insert into `sbom_supplier` |
| 12 | Query scope | The task covers all SBOMs, so a full scan is correct. Use batched pagination, with the rationale in a comment |
| 13 | Contract & sibling parity | `MigrationTrait` contract (`up`/`down`) matches m0001. Insert style matches the ingestor's conflict handling |
| 14 | CI checks | Commands from CONVENTIONS.md (e.g. `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`). Also confirm there are no `private_interfaces` warnings after the visibility change |
| 15 | Module tests (Rust) | Resolve the crates with `cargo metadata --no-deps --format-version 1`, then run `cargo test -p trustify-migration` and `cargo test -p trustify-module-ingestor` (use the package names that metadata reports) |

## Step 10 – Commit and PR (simulated)

```
feat(migration): extract SBOM suppliers into sbom_supplier table

Add supplier extraction to the m0002 supplier migration. Made
describing_packages() and suppliers() in trustify-module-ingestor public
and imported them instead of duplicating the logic; the migration crate
already depends on trustify-module-ingestor, so no new dependency is added.

Implements TC-9206
```

Run with `--trailer="Assisted-by: Claude Code (Claude Opus 5.5)"`. Then
`gh pr create --base main`. The PR description includes `Implements [TC-9206](<webUrl>)`,
the reuse rationale, the note about the migration depending on live ingestor code, and
`Closes <owner>/<repo>#<n>` if the GitHub Issue field `customfield_10747` is set.

## Step 11 – Jira (simulated)

Set `customfield_10875` to the PR URL (ADF inlineCard). Post a comment with the PR link,
a change summary, and the deviations (m0002 file created instead of modified, plus any
approved out-of-scope files), ending with the implement-task footnote. Transition to
**In Review**.
