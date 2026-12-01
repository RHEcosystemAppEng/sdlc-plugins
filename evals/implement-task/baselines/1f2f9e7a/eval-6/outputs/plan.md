# Implementation Plan – TC-9201: Add advisory severity aggregation service and endpoint

> Simulated run of `/sdlc-workflow:implement-task TC-9201`. Nothing was sent to Jira, git, GitHub or Serena. This plan describes the actions the skill would take.

## Step 0 – Validate Project Configuration

I read the project CLAUDE.md (`claude-md-mock.md`) and found all three required sections under `# Project Configuration`:
- **Repository Registry**: one entry, `trustify-backend | Rust backend service | serena_backend | ./`. PASS.
- **Jira Configuration**: Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`, Feature issue type ID `10142`. PASS. Optional fields also present: Git Pull Request field `customfield_10875`, GitHub Issue field `customfield_10747`.
- **Code Intelligence**: naming convention `mcp__<serena-instance>__<tool>`, instance `serena_backend` (rust-analyzer). PASS. Known limitation: indexing takes 30–60s on first use.

The configuration is valid, so the run continues.

## Step 0.5 – Jira Access

Every Jira call tries the Atlassian MCP first. If a call fails, the user gets the three options (REST fallback / skip / retry). With REST, calls go through `scripts/jira-client.py`.

## Step 1 – Fetch and Parse

`jira.get_issue("TC-9201")`. I capture `webUrl`, which would be `https://redhat.atlassian.net/browse/TC-9201`.

| Section | Value |
|---|---|
| Repository | trustify-backend |
| Target Branch | `main` |
| Description | Service method + REST endpoint that aggregates advisory severity counts (Critical/High/Medium/Low/total) for an SBOM |
| Files to Modify | `advisory/service/advisory.rs`, `advisory/endpoints/mod.rs`, `advisory/model/mod.rs`, `server/src/main.rs` (listed as "no changes needed") |
| Files to Create | `advisory/model/severity_summary.rs`, `advisory/endpoints/severity_summary.rs`, `tests/api/advisory_summary.rs` |
| API Changes | `GET /api/v2/sbom/{id}/advisory-summary`, which is NEW |
| Implementation Notes, Acceptance Criteria, Test Requirements | present |
| Target PR / Review Context / Bookend Type | absent |
| Dependencies | None |

- **Mode: default.** There is no Target PR and no Bookend Type. I branch `TC-9201` from `main`, open a PR into `main`, and at the end set the PR field, comment, and move the issue to In Review.
- All required sections are present, so I don't need to ask for clarification.
- **GitHub Issue** (`customfield_10747`): I read the field. If it holds a URL (plain or ADF), I parse it to `<owner>/<repo>#<number>` for the `Closes` line in the PR. If it is empty, I skip it silently.

## Step 1.5 – Verify Description Integrity

See `digest-match.md` for the full walkthrough. One digest comment was found and its `created` and `updated` timestamps are equal, so it was not edited. The stored `sha256-md:a1b2…7890` has the same tag and the same hash as the output of `scripts/sha256-digest.py`. **Match: I proceed silently, with no prompt and no warning.**

## Step 2 – Verify Dependencies

"Depends on: None", so there is nothing to check.

## Step 3 – Transition and Assign

1. `jira.user_info()` to get the current user's accountId.
2. `jira.edit_issue("TC-9201", assignee=<accountId>)`.
3. `jira.transition_issue("TC-9201", "In Progress")`.

## Step 4 – Understand the Code (Serena instance `serena_backend`)

**Structure overview**
- `mcp__serena_backend__get_symbols_overview` on:
  - `modules/fundamental/src/advisory/service/advisory.rs`
  - `modules/fundamental/src/advisory/endpoints/mod.rs`
  - `modules/fundamental/src/advisory/endpoints/get.rs`
  - `modules/fundamental/src/advisory/model/mod.rs`
  - `modules/fundamental/src/advisory/model/summary.rs`
  - `entity/src/sbom_advisory.rs`
  - `common/src/error.rs`

**Read selectively**
- `find_symbol(include_body=true)` on `AdvisoryService/fetch` and `AdvisoryService/list`, to get the `&self, id, tx: &Transactional<'_>` signature and how queries are built.
- The `get.rs` handler, for `Path<Id>` extraction, the service call, and JSON return.
- `AdvisorySummary`, to find the type of the `severity` field. It could be an enum, a `String`, or an `Option<…>`. This decides how the code buckets values and how it handles null or unknown severities.
- The `sbom_advisory` entity: its columns and its relations to `sbom` and `advisory`.
- `AppError` variants, especially NotFound, and how `.context()` is used.
- `SbomService::fetch` in `modules/fundamental/src/sbom/service/sbom.rs`, to see how the existing SBOM endpoints produce a 404 (AC2).

**Backward compatibility**
- `find_referencing_symbols` on `AdvisoryService` and on the router function in `endpoints/mod.rs`. I am only adding a method and a route, so no existing callers change.

**Pattern searches**
- `search_for_pattern` for `Router::new().route(` to see how routes are registered.
- `search_for_pattern` for any existing severity enum or ordering constant (`Severity`, `SEVERITY_`, `severity_order`), so I can reuse it under the Reuse rules.
- `search_for_pattern` for `count`/`group_by` helpers in `common/src/db/query.rs`.

**Documentation files to track for Steps 6 and 9:** `README.md`, `CONVENTIONS.md`, `docs/api.md` (REST API reference, linked from CLAUDE.md), `docs/architecture.md`.

**CONVENTIONS.md**
- The repo root (`./`, per the Registry) has `CONVENTIONS.md`. I read it and record:
  - the CI-check commands it lists (likely `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`);
  - any code-generation commands, for example OpenAPI spec generation. If there is one, its output changes get staged as part of the deliverable.

**Sibling conventions** (from `advisory/endpoints/{get,list}.rs`, `sbom/endpoints/get.rs` and `tests/api/{advisory,sbom}.rs`)

| Category | Convention |
|---|---|
| Module layout | `model/ + service/ + endpoints/` per domain; one file per endpoint handler; model submodules declared in `model/mod.rs` |
| Handlers | `async fn` taking `State`/service extension + `Path<Id>`, returning `Result<Json<T>, AppError>` |
| Errors | `Result<T, AppError>` with `.context("…")` wrapping |
| Service methods | `pub async fn verb_noun(&self, id: Id, tx: &Transactional<'_>) -> Result<T, Error>` |
| Routing | `Router::new().route("/path", get(handler))` in `endpoints/mod.rs`; `server/main.rs` mounts the module |
| Models | `#[derive(Serialize, Deserialize, Debug, Clone, PartialEq, ToSchema)]`-style structs with doc comments (I confirm the exact derives from `summary.rs`) |
| Tests | Integration tests in `tests/api/` against a real PostgreSQL test DB; `assert_eq!(resp.status(), StatusCode::OK)` |

**Things to raise before implementing**
1. **Route ownership.** The path lives under `/api/v2/sbom/{id}/…`, but the task registers it in the *advisory* module's router, which is mounted at `/api/v2/advisory`. I check whether the advisory router is nested under a prefix or mounted at the root with full paths:
   - If it uses a nested prefix, the route would resolve to `/api/v2/advisory/api/v2/sbom/...`, which is wrong. That would be a conflict between the task and the convention, and I would ask the user before going further. The choices would be to register the route with an absolute path through a separate router merged in, or to move the registration to `sbom/endpoints/mod.rs`. Moving it is out of scope and needs approval.
   - If routes are registered with full paths, I proceed as written.
2. **`server/src/main.rs`.** It is listed under Files to Modify, but the task says "no changes needed". I won't touch it. I'll only check that the advisory router is already mounted.
3. **Test target registration.** `tests/api/advisory_summary.rs` may need a `[[test]]` entry in `tests/Cargo.toml` or a `mod advisory_summary;` line in a test harness file before it compiles and runs. Neither file is listed in scope, so if one is needed it becomes a Step 9 scope flag that needs user approval.

## Step 5 – Branch (default mode)

```
git checkout main
git pull
git checkout -b TC-9201
```

## Step 6 – Implement Changes

### 6.1 `modules/fundamental/src/advisory/model/severity_summary.rs` (new)

```rust
/// Aggregated count of unique advisories per severity level for a single SBOM.
#[derive(Serialize, Deserialize, Debug, Clone, Default, PartialEq, Eq, ToSchema)]
pub struct SeveritySummary {
    /// Number of unique advisories with Critical severity.
    pub critical: u64,
    /// Number of unique advisories with High severity.
    pub high: u64,
    /// Number of unique advisories with Medium severity.
    pub medium: u64,
    /// Number of unique advisories with Low severity.
    pub low: u64,
    /// Total number of unique advisories linked to the SBOM.
    pub total: u64,
}
```

- `Default` gives all-zero counts, which covers AC4.
- I'll add a small documented helper, `fn add(&mut self, severity: …)`, that increments the right bucket and `total`.
- How `total` is defined depends on what Step 4 finds. If severities can be null or unknown, either:
  - `total` counts every unique advisory, including ones with no severity; or
  - `total` is the sum of the four buckets.

  The response contract is `total: N` and doesn't settle this. I'll go with "all unique advisories linked", document it in the struct comment, and mention it as a deviation in the Jira comment.

### 6.2 `modules/fundamental/src/advisory/model/mod.rs`

Add `pub mod severity_summary;` (and a `pub use` if the siblings re-export).

### 6.3 `modules/fundamental/src/advisory/service/advisory.rs`

```rust
/// Returns per-severity counts of unique advisories linked to the given SBOM.
///
/// Returns `Ok(None)` when the SBOM does not exist so the endpoint can map it to 404.
pub async fn severity_summary(
    &self,
    sbom_id: Id,
    tx: &Transactional<'_>,
) -> Result<Option<SeveritySummary>, Error>
```

The method does four things:
1. **Existence check.** Look up `entity::sbom` by id, the same way `SbomService::fetch` does it, or reuse that method if it is reachable without adding a new crate dependency. If the SBOM is missing, return `None`, which the endpoint turns into a 404 (AC2).
2. **Scoped query.**
   - Join `sbom_advisory` to `advisory`, filtered on `sbom_advisory.sbom_id = sbom_id`.
   - Select `advisory.id` and `severity`, with `DISTINCT` on `advisory.id` so each advisory counts once (AC3).
   - Preferred: do the aggregation in SQL (`GROUP BY severity` over a distinct sub-select, `COUNT(DISTINCT advisory.id)`). That keeps a 500-advisory SBOM well under 200ms (AC5) and avoids loading whole rows.
   - Fallback: if the query helpers make SQL grouping awkward, select only `(id, severity)` distinct pairs and fold them in memory.
3. **Bucketing.**
   - Map each severity value to its bucket. If an existing severity enum or mapping exists I reuse it; otherwise I map case-insensitively.
   - Null or unknown severities only go into `total` (defensive access on cross-module data).
   - Errors are wrapped with `.context("Failed to aggregate advisory severities for SBOM")`.
4. **Transaction.** The method uses the passed `tx`, like `fetch` and `list`.

### 6.4 `modules/fundamental/src/advisory/endpoints/severity_summary.rs` (new)

```rust
/// GET /api/v2/sbom/{id}/advisory-summary — returns severity counts of advisories linked to an SBOM.
#[utoipa::path(...)]   // if siblings annotate for OpenAPI
pub async fn get_severity_summary(
    State(service): State<AdvisoryService>,   // match get.rs extraction style
    Path(id): Path<Id>,
) -> Result<Json<SeveritySummary>, AppError> {
    let summary = service
        .severity_summary(id, &Transactional::None)
        .await
        .context("Failed to fetch advisory severity summary")?;
    summary.map(Json).ok_or_else(|| AppError::NotFound(...))   // same variant SBOM get uses
}
```

### 6.5 `modules/fundamental/src/advisory/endpoints/mod.rs`

- Add `mod severity_summary;`.
- Add `.route("/api/v2/sbom/{id}/advisory-summary", get(severity_summary::get_severity_summary))`. The exact path form follows whatever Step 4 resolves about route ownership.
- If siblings set `tower-http` cache configuration in their route builders, apply the same.

### 6.6 `server/src/main.rs`

No change. I only verify that the advisory routes are already mounted.

### Reuse decisions

- Reuse the existing severity type or enum on `AdvisorySummary` rather than defining new constants.
- Reuse the SBOM existence lookup pattern from `SbomService`.
- Reuse the query helpers in `common/src/db/query.rs` where they apply.
- Any export or inline decision goes in the commit body.

### Documentation impact

- The task has no Documentation Updates section, and no doc files are listed in scope.
- `docs/api.md` probably documents REST endpoints. Updating it would be out of scope, so I raise it as a Step 9 flag (check 6 / check 1) for the user to approve and do not edit it now.
- If `CONVENTIONS.md` defines an OpenAPI generation command, the regenerated spec gets staged as a code-generation artifact.

## Step 7 – Write Tests: `tests/api/advisory_summary.rs`

The tests follow the sibling `tests/api/advisory.rs` setup: test DB bootstrap, fixture ingestion, and the HTTP client helper. Every test gets a `///` doc comment and `// Given / // When / // Then` sections.

| Test | Given | Then (value-based assertions) |
|---|---|---|
| `test_severity_summary_counts_by_level` | SBOM linked to e.g. 2 Critical, 1 High, 3 Medium, 1 Low advisories | `assert_eq!(resp.status(), StatusCode::OK)`; `assert_eq!(body, SeveritySummary { critical: 2, high: 1, medium: 3, low: 1, total: 7 })` |
| `test_severity_summary_unknown_sbom_returns_404` | random non-existent Id | `assert_eq!(resp.status(), StatusCode::NOT_FOUND)` |
| `test_severity_summary_no_advisories_returns_zeros` | SBOM with no advisory links | status OK; `assert_eq!(body, SeveritySummary::default())` |
| `test_severity_summary_deduplicates_advisory_links` | same advisory linked to the SBOM twice (plus one other) | status OK; body equals exact struct with that advisory counted once and `total` reflecting unique count |

- Assertions compare the whole struct rather than single fields or lengths.
- The four tests have different setups and different assertion shapes, so I write them as separate functions instead of parameterizing them (Meszaros heuristic).
- I'd also consider a unit test on the `SeveritySummary` bucketing helper, mapping each severity string to its bucket. That one could be `rstest`-parameterized, but only if the repo already uses `rstest`.

Then I run the tests: `cargo test -p <crate>` for the tests crate and for the fundamental crate, with crate names resolved through `cargo metadata`, and fix any failures.

## Step 8 – Verify Acceptance Criteria

| AC | How satisfied |
|---|---|
| Returns `{critical, high, medium, low, total}` | `SeveritySummary` serialized via `Json`; test 1 |
| 404 for unknown SBOM | Existence check, `None` mapped to the same NotFound `AppError` that the SBOM get endpoint uses; test 2 |
| Unique advisories only | `DISTINCT advisory.id` / `COUNT(DISTINCT …)`; test 4 |
| Levels default to 0 | `#[derive(Default)]` plus explicit buckets; test 3 |
| <200ms at 500 advisories | Single aggregate query filtered by `sbom_id` on the join table; I check that `sbom_advisory.sbom_id` has an index, and time the request against a 500-advisory fixture locally. If the index is missing, I report it rather than add a migration, because that would be out of scope. |

## Step 9 – Self-Verification

I read `shared/self-verification.md` first, then run the checks that apply:

| # | Check | Expected result |
|---|---|---|
| 1 | Scope containment | PASS if `git diff --name-only` shows only the 3 modified and 3 created in-scope files (and `main.rs` stays untouched). Otherwise FLAGGED for `tests/Cargo.toml` or a test harness `mod` file (test registration), `docs/api.md` (endpoint docs), or a generated OpenAPI spec (allowed without approval only if it comes from a documented generation command). Each one needs explicit user approval. |
| 2 | Untracked files | Check `git status --short` in the `advisory/model`, `advisory/endpoints` and `tests/api` directories; the new files get staged deliberately. |
| 3 | Sensitive patterns | Grep `git diff HEAD` now, and `git diff --cached` after staging. |
| 4 | Dead parameters | Doesn't apply: I remove no code. |
| 5 | Duplication | Grep for existing severity counting or aggregation, e.g. in the search module or the SBOM details code. |
| 6 | Documentation currency | Fires because a new public endpoint is added. `docs/api.md` and the README endpoint lists get flagged for the user. |
| 7 | Doc scope preservation | Doesn't apply unless I replace a doc section. |
| 8 | Eval coverage | Doesn't apply: no SKILL.md changes. |
| 9 | Example consistency | Fires only if `docs/api.md` is edited, to check the JSON example against the struct. |
| 10 | Cross-section references | Paths agree across sections: the `AdvisoryService` path in Files to Modify matches Implementation Notes, and `model/severity_summary.rs` matches the `pub mod` line. One mismatch: "SeveritySummary" is a new struct, while the notes mention the existing `AdvisorySummary` (that one is only the source of `severity`), which is fine. |
| 11 | Data-flow trace | Request `Path<Id>` → handler → `AdvisoryService::severity_summary` → SBOM existence check → `sbom_advisory ⋈ advisory` distinct aggregate → `SeveritySummary` → `Json` response or 404. |
| 12 | Query scope | The aggregate is filtered by `sbom_id` at the DB level and does not load every advisory. PASS. |
| 13 | Contract & sibling parity | Contract: handler signature fits Axum and the OpenAPI annotations match siblings. Sibling parity: `.context()`, tracing/instrument attributes, and cache config match `get.rs`. Cross-module entity: read-only use of `sbom_advisory`, no write concerns. Caller-site: service is called with `Transactional` the same way the other handlers call it. |
| 14 | CI checks from CONVENTIONS.md | Run every recorded command (e.g. fmt, clippy, tests) plus any codegen. Any non-zero exit is a hard stop. |
| 15 | Module tests (Rust) | `cargo metadata --no-deps --format-version 1` to resolve the crates for `modules/fundamental/...` and `tests/...`, then `cargo test -p <fundamental-crate>` and `cargo test -p <tests-crate>`. |
| 16 | Validated-value override paths | Doesn't apply: no validated or security-relevant values are added. |

## Step 10 – Commit and Push

```
git add modules/fundamental/src/advisory/model/severity_summary.rs \
        modules/fundamental/src/advisory/model/mod.rs \
        modules/fundamental/src/advisory/service/advisory.rs \
        modules/fundamental/src/advisory/endpoints/severity_summary.rs \
        modules/fundamental/src/advisory/endpoints/mod.rs \
        tests/api/advisory_summary.rs   # + any user-approved out-of-scope files
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(advisory): add SBOM advisory severity summary endpoint

Add AdvisoryService::severity_summary and GET /api/v2/sbom/{id}/advisory-summary
returning unique-advisory counts per severity (critical/high/medium/low) and total.
Returns 404 for unknown SBOMs; levels default to 0.

Implements TC-9201"
```

**Fork detection:** `git remote get-url upstream`.

**Open the PR:**
- No fork: `git push -u origin TC-9201`, then `gh pr create --base main --title "feat(advisory): add SBOM advisory severity summary endpoint" --body ...`
- Fork: `gh pr create -R <upstream-owner/repo> --head <fork-owner>:TC-9201 --base main ...`

**PR body contents:**
- Summary of the change.
- `Implements [TC-9201](https://redhat.atlassian.net/browse/TC-9201)`.
- `Closes <owner>/<repo>#<n>`, only if the GitHub Issue field was populated.
- Reuse decisions and test notes.

## Step 11 – Update Jira (default mode)

1. Set `customfield_10875` to the PR URL as ADF:
   `{"type":"doc","version":1,"content":[{"type":"paragraph","content":[{"type":"inlineCard","attrs":{"url":"<PR-URL>"}}]}]}`
2. Post a comment with three parts:
   - the PR link and a summary of the changes;
   - deviations: the `total` semantics, the route-ownership decision, and any approved out-of-scope files;
   - the footnote, as a rule followed by "This comment was AI-generated by [sdlc-workflow/implement-task](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1."
3. Transition the issue to **In Review**.
