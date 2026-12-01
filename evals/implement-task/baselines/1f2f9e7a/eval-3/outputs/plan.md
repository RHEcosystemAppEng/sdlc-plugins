# Implementation Plan — TC-9203: Add package license filter to list endpoint

> Dry-run plan produced by following `/sdlc-workflow:implement-task`. No repository files
> were modified, and no external tools (Jira, git, gh, Serena) were called. Steps that would
> call those tools are described as "would do".

---

## Step 0 — Validate Project Configuration

Checked `claude-md-mock.md` (the trustify-backend CLAUDE.md):

| Required section | Status |
|---|---|
| `## Repository Registry` (at least one row) | PASS — `trustify-backend`, Serena instance `serena_backend`, path `./` |
| `## Jira Configuration` (Project key, Cloud ID, Feature issue type ID) | PASS — `TC`, `2b9e35e3-...`, `10142` |
| `## Code Intelligence` (tool naming convention) | PASS — `mcp__<serena-instance>__<tool>`; one instance, `serena_backend` (rust-analyzer) |

Optional fields that are present: Git Pull Request custom field `customfield_10875` and GitHub Issue custom field `customfield_10747`.

## Step 0.5 — Jira access

Would try the Atlassian MCP first, and offer the REST fallback only if MCP failed. In this eval the task came from `task-with-reuse.md`, so no Jira call was made.

## Step 1 — Fetch and parse the task

| Section | Value |
|---|---|
| Repository | trustify-backend |
| Target Branch | `main` |
| Target PR | absent |
| Bookend Type | absent |
| **Mode** | **default**: runs Steps 1–11, creates branch `TC-9203` from `main`, opens a PR against `main`, then sets the PR field, comments, and moves the issue to In Review |
| Dependencies | None |
| GitHub Issue (customfield_10747) | would read it from the issue. The mock has no value, so the `Closes` line is skipped |
| webUrl | would capture it, e.g. `https://redhat.atlassian.net/browse/TC-9203` |

Every required section is present (Repository, Target Branch, Description, Files to Modify/Create, API Changes, Implementation Notes, Acceptance Criteria, Test Requirements). There is also a **Reuse Candidates** section. It is not in the required list, but I treat it as binding input for Step 6 Reuse.

## Step 1.5 — Description integrity

Would fetch the comments and look for `[sdlc-workflow] Description digest:`. No comments are available in this eval, so the outcome is the no-digest path: log a warning and continue.

## Step 2 — Dependencies

The task says "Depends on: None", so there is nothing to check.

## Step 3 — Jira transition

Would call `jira.user_info()`, assign the issue to that user, and move it to **In Progress**. Skipped here because this is an eval.

---

## Step 4 — Understand the code (would use `serena_backend`)

Planned Serena calls. Note the CLAUDE.md limitation: rust-analyzer may need 30–60 seconds to index on first use.

1. `mcp__serena_backend__get_symbols_overview` on:
   - `modules/fundamental/src/package/endpoints/list.rs`: the list handler and its current Query/params struct
   - `modules/fundamental/src/package/service/mod.rs`: `PackageService` and its `list` method
   - `modules/fundamental/src/advisory/endpoints/list.rs`: the sibling with the `severity` filter, which is the pattern to copy
   - `common/src/db/query.rs`: `apply_filter` and the other query helpers
   - `entity/src/package_license.rs`: the join entity, its `Relation` enum and columns
2. `find_symbol(include_body=true)` on `apply_filter`, the advisory list handler and Query struct, `AdvisoryService::list`, `PackageService::list`, and `entity::package_license::{Model, Relation, Column}`.
3. `find_referencing_symbols` on `PackageService::list`. Adding a parameter changes the signature, so I need every caller (the endpoint, plus any use in `modules/search` or the tests) to keep compatibility.
4. `search_for_pattern` for:
   - `license`, `spdx`, and `Spdx` across `common/` and `modules/`, to find any existing SPDX/license validation helper before writing one
   - severity validation in the advisory module, to see how an invalid filter value becomes a 400 (`AppError::BadRequest` or similar in `common/src/error.rs`)
   - naming variants such as `LicenseFilter`, `license_filter`, and `LICENSE_`, to avoid duplicating constants or types

**Documentation files identified:** `README.md`, `CONVENTIONS.md`, `docs/api.md` (the REST API reference, which likely documents `GET /api/v2/package` query parameters), and `docs/architecture.md` (no impact expected).

**CONVENTIONS.md:** it exists at the repo root (`./CONVENTIONS.md`). I would read it and record the CI-check commands for Step 9 check 14 (typically `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`). I would also record any OpenAPI generation command, because adding a query parameter may change a generated `openapi.yaml`, and that artifact gets committed.

**Conventions found in siblings** (from repo-backend.md, to be confirmed with Serena):

- **Module layout:** `model/ + service/ + endpoints/`. The endpoint extracts query params and delegates to the service. The service builds the SeaORM query.
- **Errors:** handlers return `Result<T, AppError>` and wrap errors with `.context()`. `AppError` implements `IntoResponse` (`common/src/error.rs`).
- **Responses:** list endpoints return `PaginatedResults<T>` (`common/src/model/paginated.rs`).
- **Query building:** use the shared helpers in `common/src/db/query.rs`. No ad-hoc string SQL.
- **Filters:** an optional field on the endpoint's `Query` struct, as with `severity: Option<String>` in the advisory list endpoint.
- **Tests:** integration tests in `tests/api/<domain>.rs` against a real PostgreSQL test DB, using `assert_eq!(resp.status(), StatusCode::OK)`.
- **Conflict with skill guidance:** if sibling tests only check lengths, I would still assert on values (package names and licenses), because the skill's guidance takes precedence. I would record this conflict.

**Convention conflicts with the task:** none found. The task tells me to follow the advisory pattern and the shared helpers, which matches the conventions.

## Step 5 — Branch (default mode)

```
git checkout main
git pull
git checkout -b TC-9203
```
(Not executed.)

---

## Step 6 — Implement changes

### File 1 (modify): `modules/fundamental/src/package/endpoints/list.rs`

- Add an optional field to the package list Query struct, matching the advisory `severity` field:
  ```rust
  /// Optional license filter: one SPDX identifier or a comma-separated list (e.g. `MIT,Apache-2.0`).
  #[serde(default)]
  pub license: Option<String>,
  ```
  If the advisory struct derives `utoipa::IntoParams`, add the same `#[param(...)]` doc attribute here so the OpenAPI spec shows the new parameter.
- In the handler, validate `license` before calling the service:
  - split on `,`, trim each value, and reject empty segments (for example `license=` or `license=MIT,,`)
  - reject values that are not SPDX identifiers, returning `AppError::BadRequest(...)` (HTTP 400). Use whichever validation the advisory endpoint applies to `severity`. If none exists, use a small validator: SPDX short identifiers match `[A-Za-z0-9.+-]+`, and `apply_filter` handles splitting. If Step 4 finds an existing SPDX validator (for example the `spdx` crate already in `Cargo.toml`), use it.
- Pass the validated `license` filter to `PackageService::list(...)`. Leave the return type as `PaginatedResults<PackageSummary>`. The response shape does not change.

### File 2 (modify): `modules/fundamental/src/package/service/mod.rs`

- Add a `license: Option<&str>` parameter (or the filter type `apply_filter` expects) to `PackageService::list`, in the same position and style as `AdvisoryService::list` takes `severity`. Update the doc comment.
- When a license filter is present:
  - join `package` to `package_license` through the SeaORM relation in `entity/src/package_license.rs` (`.join(JoinType::InnerJoin, package_license::Relation::Package.def().rev())` or the relation the entity defines). No raw SQL.
  - call `common::db::query::apply_filter(select, package_license::Column::License, license)` (or the column it maps to, such as `LicenseId` or `SpdxId`). This produces `= 'MIT'` for one value and `IN ('MIT','Apache-2.0')` for several.
  - add `.distinct()` (or group by `package.id`). A package with two matching licenses would otherwise appear twice and inflate the pagination count. This is a correctness detail that the advisory filter might not need, because severity is a column on the advisory row.
- When no filter is given, leave the query unchanged (no join), so existing behavior and performance stay the same.
- Pagination and sorting stay as they are, applied after the filter. The total count comes from the filtered query.
- Callers: `find_referencing_symbols` results get updated. The package list endpoint is the expected caller. Any other caller (for example in `modules/search`) would pass `None`. A caller outside the listed files would be raised as a Step 9 scope flag, not edited silently.

### File 3 (create): `tests/api/package_license_filter.rs`

Integration tests that follow `tests/api/sbom.rs` and `tests/api/advisory.rs` (same test DB bootstrap, HTTP client, and `assert_eq!(resp.status(), StatusCode::OK)`). Fixture: ingest or seed packages `pkg-mit` (MIT), `pkg-apache` (Apache-2.0), `pkg-gpl` (GPL-3.0-only), and optionally `pkg-dual` (MIT and Apache-2.0) to check deduplication.

| Test | Covers |
|---|---|
| `/// Verifies ?license=MIT returns only MIT-licensed packages.` `test_license_filter_single` | AC1, TR1. Asserts the set of returned names is exactly `{pkg-mit, pkg-dual}` and every item's `license` includes MIT |
| `/// Verifies ?license=MIT,Apache-2.0 returns packages matching any listed license.` `test_license_filter_multi` | AC2, TR2. Asserts names equal `{pkg-mit, pkg-apache, pkg-dual}`, `pkg-dual` appears once, and `total` matches |
| `/// Verifies omitting license returns all packages unchanged.` `test_no_license_filter_returns_all` | AC3, TR3. Asserts every seeded package is present |
| `/// Verifies the response shape stays PaginatedResults<PackageSummary>.` (can be folded into the single-filter test) | AC4. Deserializes into `PaginatedResults<PackageSummary>` and asserts the `items` and `total` fields |
| `/// Verifies invalid license values return 400 Bad Request.` `test_invalid_license_returns_400` | AC5, TR4. Parameterized with `rstest` only if `tests/` already uses it. Otherwise a loop over `["", "MIT,,", "bad license!", "%00"]`, each asserting `StatusCode::BAD_REQUEST` |

Each non-trivial test has `// Given`, `// When`, and `// Then` sections. Every test has a `///` doc comment.

**Test registration:** `tests/` is its own crate (`tests/Cargo.toml`). Depending on how existing files are wired, it may need a `[[test]]` entry in `tests/Cargo.toml` or a `mod package_license_filter;` line in an aggregator. That file is not in Files to Modify, so it becomes a **Step 9 scope flag** that needs user approval before commit.

### Documentation impact

The task has no Documentation Updates section, and no doc file is in the listed files. `docs/api.md` probably documents `GET /api/v2/package` parameters, so it is raised as a **Step 9 scope flag** (proposing a line for `license`) rather than edited directly. If CONVENTIONS.md has an OpenAPI generation command, its output is committed as a code-gen artifact without needing approval.

### Code quality

- Every new public field or function gets a `///` doc comment (the Query field, any new validator, the updated `list` doc).
- Defensive access: the filter value is `Option`, handled with `if let Some(..)` or `.as_deref()`. Package rows with no license rows simply don't match the inner join, and this does not panic.

## Step 7 — Tests

Run `cargo test -p <tests crate>` and `cargo test -p <fundamental crate>`, with crate names resolved through `cargo metadata` (see check 15), then fix failures.

## Step 8 — Acceptance criteria

| AC | How it's satisfied |
|---|---|
| `?license=MIT` returns only MIT packages | join on `package_license`, then `apply_filter` with one value; `test_license_filter_single` |
| `?license=MIT,Apache-2.0` returns packages matching either | `apply_filter` produces an IN clause, plus `.distinct()`; `test_license_filter_multi` |
| No parameter returns all packages | the filter branch is skipped when `None`; `test_no_license_filter_returns_all` |
| Response shape unchanged | handler still returns `PaginatedResults<PackageSummary>`; shape assertion in the tests |
| Invalid values return 400 | handler validation returns `AppError::BadRequest`; `test_invalid_license_returns_400` |

## Step 9 — Self-verification (planned results)

| # | Check | Expected |
|---|---|---|
| 1 | Scope containment | FLAGGED, needs user approval: `tests/Cargo.toml` (or the test aggregator) for registering the new test file; `docs/api.md` (proposed doc line); any other `PackageService::list` caller found in Step 4. Everything else is within the 3 listed files |
| 2 | Untracked files | PASS. The only expected untracked file is `tests/api/package_license_filter.rs`, which is in scope |
| 3 | Sensitive patterns | PASS. Would run `git diff HEAD` and `git diff --cached` through the grep pattern |
| 4 | Dead parameters | Does not fire (no code removed) |
| 5 | Duplication | PASS. Reuses `apply_filter`, the advisory Query pattern, and the `package_license` entity. The only new logic is SPDX-token validation, used only after confirming no existing validator in Step 4 |
| 6 | Documentation currency | FLAGGED: `docs/api.md` (same flag as check 1) |
| 10 | Cross-section references | PASS. Paths agree across Files to Modify, Implementation Notes, Reuse Candidates, and the repo tree |
| 11 | Data-flow trace | Query string `license`, then the serde Query struct, then validation (400 on failure), then `PackageService::list(license)`, then join on `package_license`, `apply_filter`, distinct, paginate, then `PaginatedResults<PackageSummary>` JSON. Complete |
| 12 | Query scope | Does not fire (no batch operation). The filter is pushed down to SQL rather than applied in memory |
| 13 | Contract & sibling parity | Contract: the handler signature still matches the Axum route in `endpoints/mod.rs`. Sibling parity: matches the advisory `severity` handling (Query field, validation, error type, `.context()`). Cross-module entity: read-only use of `package_license`, so there are no write concerns. Caller-site: `apply_filter` is called the same way the advisory service calls it |
| 14 | CI checks | Would run every command from CONVENTIONS.md (e.g. fmt, clippy, test) and any OpenAPI generation command, staging the regenerated spec. Any failure is a hard stop |
| 15 | Module tests (Rust) | `cargo metadata --no-deps --format-version 1` to resolve the crates for `modules/fundamental/...` and `tests/...`, then `cargo test -p <fundamental-crate>` and `cargo test -p <tests-crate>` |
| 16 | Validated-value override paths | Fires lightly because the license value is validated. After validation the value goes straight into `apply_filter`, and no later merge or override writes the filter, so PASS with no conflict test needed |

## Step 10 — Commit and PR (would do)

```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(package): add license filter to package list endpoint

Add optional `license` query parameter to GET /api/v2/package supporting
single and comma-separated SPDX identifiers. Reuses common::db::query::apply_filter
and joins through the package_license entity, mirroring the advisory severity filter.

Implements TC-9203"
```
Fork detection with `git remote get-url upstream`, then `gh pr create --base main ...`. The PR body contains `Implements [TC-9203](<webUrl>)`, a summary, and the reuse notes (including any exporting or inlining decisions from the reuse rules). It has no `Closes` line because the GitHub Issue field is empty.

## Step 11 — Jira (would do)

Set `customfield_10875` to the PR URL (ADF `inlineCard`). Comment with the PR link, a summary, and deviations (for example the `.distinct()` addition and the test registration edit, if approved), ending with the `implement-task` comment footnote. Move the issue to **In Review**.
