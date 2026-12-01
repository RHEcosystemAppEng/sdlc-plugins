# Implementation Plan — TC-9205: Add migration to drop status table column

## Step 0 – Project Configuration validation
`claude-md-mock.md` contains `# Project Configuration` with:
- Repository Registry: `trustify-backend` → Serena instance `serena_backend`, path `./` — PASS
- Jira Configuration: Project key `TC`, Cloud ID, Feature issue type ID `10142` — PASS
  (also Git Pull Request field `customfield_10875`, GitHub Issue field `customfield_10747`)
- Code Intelligence: tool naming `mcp__<serena-instance>__<tool>`, instance `serena_backend` (rust-analyzer) — PASS

## Step 1 – Parsed task
| Section | Value |
|---|---|
| Repository | trustify-backend |
| Target Branch | **TC-9005** (feature branch of parent feature TC-9005 — "is incorporated by TC-9005") |
| Target PR | absent |
| Bookend Type | absent |
| Files to Modify | `migration/src/lib.rs` |
| Files to Create | `migration/src/m0002_drop_advisory_status/mod.rs` |
| API Changes | none |
| Dependencies | None |
| GitHub Issue (customfield_10747) | read from issue; if empty, skip silently (no `Closes` line) |

All required sections present. `webUrl` captured: `https://redhat.atlassian.net/browse/TC-9205`.

### Mode resolution
No Target PR, no Bookend Type → **default** mode, with `<target-branch>` = `TC-9005`.
Steps 1–11 all run. The task branch is created from the feature branch `TC-9005`
(NOT from `main`), and the PR targets `TC-9005` (NOT `main`).

## Step 1.5 – Description integrity
Would call `jira.get_issue_comments(TC-9205)`, find the latest comment starting with
`[sdlc-workflow] Description digest:`, compute digest via
`python3 scripts/sha256-digest.py /tmp/desc-TC-9205.txt`, and compare. If absent, warn and proceed.
(Not executed in this eval.)

## Step 2 – Dependencies
"Depends on: None" → nothing to verify.

## Step 3 – Jira transition
`jira.user_info()` → `jira.edit_issue(TC-9205, assignee=<accountId>)` →
`jira.transition_issue(TC-9205, "In Progress")`. (Not executed.)

## Step 4 – Understand the code (serena_backend)
- `mcp__serena_backend__get_symbols_overview("migration/src/lib.rs")` — locate `Migrator`, `MigratorTrait` impl, `migrations()` vec, `mod m0001_initial;` declaration.
- `mcp__serena_backend__get_symbols_overview("migration/src/m0001_initial/mod.rs")` + `find_symbol("Migration", include_body=true)` — confirm `DeriveMigrationName`, `MigrationTrait` impl with `up`/`down`, and the `Advisory` `DeriveIden` enum (incl. `Status` variant).
- **Precondition check (Implementation Notes + AC #4):** `mcp__serena_backend__search_for_pattern("status", relative_path="entity/src/advisory.rs")` and across `modules/` (`modules/fundamental/src/advisory/**`, `modules/ingestor/src/graph/advisory/mod.rs`, `modules/search/**`) and `tests/api/advisory.rs` for `Column::Status`, `.status`, `"status"`. If any service/entity code still references the column, STOP and report to the user (dropping would break it).
- `find_referencing_symbols` on `Migrator::migrations` — only callers are the server startup / test harness; appending to the vec is backward compatible.
- CONVENTIONS.md at repo root: read; extract CI check commands (e.g. `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`) and any codegen commands (e.g. OpenAPI generation — not expected to change for a migration-only task).
- Docs identified: `README.md`, `CONVENTIONS.md`, `docs/architecture.md`. No public API change → no doc update expected.
- Sibling convention analysis: see `conventions.md`.

## Step 5 – Branch operations (default mode, target branch = TC-9005)
```
git checkout TC-9005
git pull
git checkout -b TC-9205
```
(If `TC-9005` does not exist locally: `git fetch origin && git checkout -b TC-9005 origin/TC-9005` first. The feature branch is expected to exist because the create-branch bookend task for TC-9005 runs before this task.)

## Step 6 – Implementation
| # | File | Action | Detail |
|---|---|---|---|
| 1 | `migration/src/m0002_drop_advisory_status/mod.rs` | create | `Migration` struct (`DeriveMigrationName`), `MigrationTrait` impl: `up` drops `advisory.status`, `down` re-adds it as nullable string; local `Advisory` `DeriveIden` enum; doc comments; `#[cfg(test)]` tests — see `file-1-m0002-drop-advisory-status.md` |
| 2 | `migration/src/lib.rs` | modify | add `mod m0002_drop_advisory_status;` and `Box::new(m0002_drop_advisory_status::Migration)` after `m0001_initial` in `migrations()` — see `file-2-migration-lib.md` |

Reuse decision: the `Advisory` iden in `m0001_initial` is module-private. Rather than
exporting it, the new migration declares its own local `Advisory { Table, Status }` iden —
this is the SeaORM convention (migrations are immutable snapshots and must not couple to
each other or to `entity/`). Recorded in the commit body.

No entity / service changes (entity already lacks `status`; AC #4 is satisfied by verification, not edits).

## Step 7 – Tests
Placed in a `#[cfg(test)] mod tests` in the new migration file (in scope) — see file-1:
- `migration_up_drops_status_column` — apply all migrations on test DB, assert `advisory` columns do not include `status`.
- `migration_down_readds_status_column_as_nullable_string` — apply up, then roll back one (`Migrator::down(&db, Some(1))`), assert `status` present, `data_type == "character varying"`, `is_nullable == "YES"`.
- `advisory_queries_work_after_status_drop` — after up, run `entity::advisory::Entity::find().all(&db)` and insert/select a row; assert the inserted row's id/key fields by value.
Plus run existing `tests/api/advisory.rs` (unchanged) to satisfy "existing advisory queries still work".
No parameterization: the three tests differ in setup/assertions (Meszaros → individual tests).
If the project's test harness for DB tests lives only in `tests/`, adding a test there would be a scope flag requiring user approval (Step 9 check 1).

## Step 8 – Acceptance criteria
- [x] up drops `status` from `advisory` — `alter_table(...drop_column(Advisory::Status))`
- [x] down re-adds as nullable string — `ColumnDef::new(Advisory::Status).string().null()`
- [x] registered in `migration/src/lib.rs`
- [x] no service/entity references `status` — verified by Step 4 search (stop if not)

## Step 9 – Self-verification (planned results)
- 1 Scope containment: PASS — diff = `migration/src/lib.rs`, `migration/src/m0002_drop_advisory_status/mod.rs` only. (Possible `migration/Cargo.toml` dev-deps for tests, e.g. `tokio`/test DB helper, would be FLAGGED for approval.)
- 2 Untracked files: PASS — new dir `m0002_drop_advisory_status/` is referenced by `mod` declaration and staged intentionally.
- 3 Sensitive patterns: PASS — no secrets/credentials/URLs.
- 5 Duplication: PASS — local iden enum is intentional per migration convention.
- 10 Cross-section references: PASS — paths consistent across Files to Modify/Create/Notes.
- 11 Data-flow trace: PASS — Migrator::migrations() → server/test startup `Migrator::up` → ALTER TABLE advisory DROP COLUMN status; down path → ADD COLUMN status varchar NULL.
- 12 Query scope: N/A (schema DDL, no record iteration).
- 13 Contract & sibling parity: Contract — `MigrationTrait::up/down` both implemented with `&SchemaManager` → `Result<(), DbErr>`; sibling parity — matches m0001 structure; cross-module entity — no module writes `advisory.status`; caller-site — registration identical to m0001.
- 14 CI checks: run every command from CONVENTIONS.md (e.g. `cargo fmt --check`, `cargo clippy ... -D warnings`); hard stop on non-zero.
- 15 Module tests (Rust): `cargo metadata --no-deps --format-version 1` → resolve package for `migration/src/...` (expected `migration`, but use metadata name) → `cargo test -p <migration-crate-name>`; also `cargo test -p <tests-crate-name>` for advisory API tests.
- 6/7/8/9/16: do not fire.

## Step 10 – Commit and PR
Commit:
```
git add migration/src/lib.rs migration/src/m0002_drop_advisory_status/mod.rs
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(migration): drop deprecated status column from advisory table

Add m0002_drop_advisory_status migration. The status column was superseded
by the severity enum and is no longer read or written by entity or service
code. The down migration re-adds it as a nullable string to allow rollback.

The migration declares its own local Advisory iden instead of exporting the
one from m0001_initial, keeping migrations self-contained snapshots.

Implements TC-9205"
```
Fork detection: `git remote get-url upstream 2>/dev/null`.
Push and PR (base is the feature branch, passed explicitly):
```
git push -u origin TC-9205
gh pr create --base TC-9005 --head TC-9205 \
  --title "feat(migration): drop deprecated status column from advisory table" \
  --body "<body>"
# fork variant:
gh pr create -R <upstream-owner/repo> --head <fork-owner>:TC-9205 --base TC-9005 ...
```
PR body:
```
## Summary
- Add `m0002_drop_advisory_status` migration dropping `advisory.status` (replaced by `severity`)
- `down` re-adds `status` as nullable `varchar` for rollback
- Register migration in `migration/src/lib.rs`

Part of feature branch `TC-9005`.

Implements [TC-9205](https://redhat.atlassian.net/browse/TC-9205)
Closes <owner>/<repo>#<number>   <- only if customfield_10747 is set

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```
The PR does NOT target `main`; the feature branch is merged to main later by the
TC-9005 merge-branch bookend task.

## Step 11 – Jira
- `jira.update_issue(TC-9205, fields={"customfield_10875": {ADF doc with inlineCard url=<PR-URL>}})`
- `jira.add_comment(TC-9205, ...)`: PR link, summary of changes (new migration + registration, tests), deviations (none; note local iden choice), ending with rule + footnote "This comment was AI-generated by sdlc-workflow/implement-task v0.14.1".
- `jira.transition_issue(TC-9205, "In Review")`.
