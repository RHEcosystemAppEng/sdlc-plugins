# Implementation Plan — TC-9207: Remove version-based filter from SBOM list endpoint

## Step 0 – Project Configuration validation

`claude-md-mock.md` contains all required sections under `# Project Configuration`:

- Repository Registry: `trustify-backend` → Serena instance `serena_backend`, path `./`
- Jira Configuration: Project key `TC`, Cloud ID, Feature issue type ID `10142`, PR field
  `customfield_10875`, GitHub Issue field `customfield_10747`
- Code Intelligence: `mcp__<serena-instance>__<tool>` naming; `serena_backend` (rust-analyzer)

Result: PASS. Execution continues.

## Step 1 – Parse task and resolve mode

| Section | Value |
|---|---|
| Repository | trustify-backend |
| Target Branch | `main` |
| Target PR | none |
| Bookend Type | none |
| Dependencies | none |

**Mode: default.** Every step 1–11 runs. Branch `TC-9207` is created from `main`, the PR
targets `main`, and Jira goes to In Review.

All required sections are present, so there is nothing to ask the user before starting.

## Step 1.5 / 2 / 3 – Jira (simulated, not executed)

- Step 1.5: fetch comments, find the `[sdlc-workflow] Description digest:` comment, and
  compare digests. Not executed in this eval.
- Step 2: no dependencies, so nothing to verify.
- Step 3: assign the issue to the current user and move it to In Progress. Not executed.

## Step 4 – Understand the code (planned Serena calls)

1. `mcp__serena_backend__get_symbols_overview` on
   `modules/fundamental/src/sbom/service/sbom.rs` and
   `modules/fundamental/src/sbom/endpoints/list.rs`.
2. `mcp__serena_backend__find_symbol("SbomService/list", include_body=true)` to read the
   `VersionMatches` filter block and see exactly where `version_filter` is used.
3. `mcp__serena_backend__find_referencing_symbols("SbomService/list")` to list every caller.
   The expected callers are the 3 named in the Implementation Notes: `endpoints/list.rs`,
   `modules/search/src/service/mod.rs`, and `tests/api/sbom.rs`. Any extra caller found here
   would also be updated and flagged.
4. `mcp__serena_backend__search_for_pattern("VersionMatches")` to check whether the filter
   type is used anywhere else. If it is not, it may become dead code too (see below).
5. `mcp__serena_backend__search_for_pattern("version")` in
   `modules/fundamental/src/sbom/endpoints/` to find the query-param struct (for example a
   `ListParams { version: Option<String>, .. }`) and any `utoipa` `IntoParams` / OpenAPI
   annotations.
6. Read `CONVENTIONS.md` at the repo root to get the CI check commands (fmt, clippy, test,
   and possibly OpenAPI spec generation).
7. Sibling conventions: check `advisory/service/advisory.rs::list` and
   `package/service/mod.rs::list`. They are expected to use the signature
   `list(&self, search: Query, paginated: Paginated, tx: &Transactional<'_>)`. After this
   change, `SbomService::list` will match them.
8. Docs to check: `README.md`, `docs/api.md` (REST API reference, which may document the
   `version` query param), and the OpenAPI spec if the repo commits one.

## Step 5 – Branch

```
git checkout main && git pull && git checkout -b TC-9207
```

## Step 6 – Changes per file

### 1. `modules/fundamental/src/sbom/service/sbom.rs` (in scope)

- Delete the code in `list` that builds and applies the `VersionMatches` filter from
  `version_filter`. This includes any `if !version_filter.is_empty() { ... }` guard.
- Keep the rest of the query pipeline exactly as it is: search filtering via `Query`,
  sorting, pagination via `Paginated`, the transaction, and the
  `PaginatedResults<SbomSummary>` mapping.
- **Handling `version_filter` after the logic is removed:** the parameter now has no uses
  in the body. It is a dead parameter, so **remove it from the signature**. Do not rename
  it to `_version_filter`, do not add `#[allow(unused_variables)]`, and do not leave it in
  "for compatibility". New signature:

  ```rust
  pub async fn list(
      &self,
      search: Query,
      paginated: Paginated,
      tx: &Transactional<'_>,
  ) -> Result<PaginatedResults<SbomSummary>, AppError>
  ```

  The task requires this directly ("After the service method no longer accepts
  `version_filter`..." and AC "All call sites compile and pass without the version_filter
  argument"). Self-verification check #4 (Dead parameters) also requires it.
- Remove any `use` of `VersionMatches` that becomes unused. If `VersionMatches` has no
  other users anywhere in the workspace, it is now dead code. It lives outside the listed
  files (probably in `common/src/db/query.rs` or the sbom module), so I would **not**
  delete it myself. I would report it to the user as a possible follow-up.
- Update the doc comment on `list` if it mentions version filtering.

### 2. `modules/fundamental/src/sbom/endpoints/list.rs` (in scope)

- Remove the `version` field from the query-parameter extraction struct. If that struct
  only held `version`, remove the struct and the `Query<...>` extractor argument from the
  handler.
- Remove `version` from any `#[utoipa::path(params(...))]` / `IntoParams` annotation so the
  OpenAPI docs no longer advertise it.
- Change the service call from
  `service.list(search, paginated, &version, &tx)` (or `version.as_deref().unwrap_or("")`)
  to `service.list(search, paginated, &tx)`.
- Note on behaviour: clients that still send `?version=...` get one of two results. If the
  extractor is `Query<T>` without `deny_unknown_fields`, the param is silently ignored. If
  the struct denies unknown fields, the request is rejected. I would report which one
  applies (it should be "silently ignored", in line with the sibling endpoints) in the PR
  description as an API change.

### 3. `tests/api/sbom.rs` (in scope)

- **Delete** `test_list_sboms_version_filtered`. The feature it tests no longer exists, and
  rewriting it to assert that the parameter is ignored would test behaviour nobody asked
  for. Optional alternative if a reviewer wants it: a short test, with a doc comment and
  Given/When/Then sections, that sends `?version=x` and checks that the result equals the
  unfiltered list using value-based assertions on SBOM IDs. Default plan: delete.
- Update every remaining direct call to `SbomService::list(...)` in this file by dropping
  the version argument (for example `""`, `"1.0"`, `"2.3.1"`).
- If a fixture or helper existed only to seed version-specific SBOMs for the deleted test,
  and nothing else uses it, remove it. Otherwise leave it.

### 4. `modules/search/src/service/mod.rs` (OUT OF SCOPE, needed for compilation)

- This file is **not** listed in Files to Modify. It is still a required call site:
  `SearchService` calls `SbomService::list(..., "", ...)` with an empty version filter. Once
  the signature changes, the workspace will not compile unless this call drops the `""`
  argument as well.
- Change: `sbom_service.list(query, paginated, "", &tx)` → `sbom_service.list(query, paginated, &tx)`.
- Per Step 6 / Step 9 check #1 (Scope containment), this edit is **listed for explicit user
  approval before commit** with the reason "required call-site update after removing dead
  `version_filter` parameter; listed in Implementation Notes as call site #2". It is not
  committed until the user approves it.

### Documentation

- There is no Documentation Updates section. `docs/api.md` probably documents the `version`
  query parameter on `GET /api/v2/sbom`, but it is not in Files to Modify. It goes into
  Step 9 (checks #1 and #6) as an out-of-scope doc to approve, not as an automatic edit.
- If `CONVENTIONS.md` lists an OpenAPI generation command (for example
  `cargo xtask openapi`), run it in Step 9. The regenerated `openapi.yaml` is staged as a
  code-generation artifact.

## Step 7 – Tests

- Delete `test_list_sboms_version_filtered`.
- Run the per-crate tests (see Step 9 #15). No new tests are needed: the change only
  removes code, and the other SBOM list tests must keep passing unchanged (Test
  Requirement 2).

## Step 8 – Acceptance Criteria

| AC | How it is met |
|---|---|
| `list` no longer filters by version | `VersionMatches` filter block removed; `version_filter` param removed |
| `version` query param not extracted or accepted | removed from params struct, extractor, and OpenAPI annotations in `list.rs` |
| All call sites compile without version_filter | endpoint, search service, and tests updated; `cargo check --workspace` + clippy |
| Existing non-version tests pass | `cargo test -p <crate>` for each touched crate |

## Step 9 – Self-verification (checks that fire)

| # | Check | Expected result |
|---|---|---|
| 1 | Scope containment | FLAGGED `modules/search/src/service/mod.rs` (required call site, ask for approval); also `docs/api.md` / generated OpenAPI spec if changed |
| 2 | Untracked files | PASS (no new files) |
| 3 | Sensitive patterns | PASS |
| 4 | Dead parameters | Fires because the removed lines referenced `version_filter`. Resolved by removing the param and updating all 3 callers. Also checks the handler for a now-unused `version`/`Query` extractor argument. See parameter-cleanup.md |
| 6 | Documentation currency | Fires (public API changed). FLAGGED `docs/api.md` if it documents `version` |
| 10 | Cross-section references | PASS: paths in Files to Modify match the Implementation Notes |
| 13 | Contract & sibling parity | Sibling parity: signature now matches `AdvisoryService::list` / `PackageService::list`. Caller-site: all callers use the same 3-arg form |
| 14 | CI checks | Run `CONVENTIONS.md` commands (for example `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, which catches unused imports/params). Any failure is a hard stop |
| 15 | Module tests (Rust) | `cargo metadata` → crates for `fundamental`, `search`, and the `tests` crate → `cargo test -p <each>` |

Not firing: #5 (no new logic), #7, #8, #9, #11 (removal, not a new feature), #12, #16.

## Step 10 – Commit and PR

```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "refactor(sbom): remove version filter from SBOM list endpoint

Remove VersionMatches filtering from SbomService::list and drop the now-dead
version_filter parameter. Update all call sites (list endpoint, search service,
integration tests) and remove test_list_sboms_version_filtered.

Implements TC-9207"
```

No `upstream` remote → `gh pr create --base main`. The PR body includes
`Implements [TC-9207](<webUrl>)`, the API change note (the `version` query param is
removed from `GET /api/v2/sbom`), the approved out-of-scope search-service edit, and a
`Closes owner/repo#N` line if the GitHub Issue field is set.

## Step 11 – Jira (simulated)

- Set `customfield_10875` to the PR URL (ADF inlineCard).
- Add a comment with the PR link, summary, and deviations: the search service call-site
  edit, and the `VersionMatches` dead-code follow-up if it applies. End the comment with
  the implement-task footnote.
- Transition the issue to In Review.
