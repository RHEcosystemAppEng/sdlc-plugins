# Implementation Plan — TC-9210

**Summary**: Add severity-sorted remediation list to SBOM risk report
**Repository**: trustify-backend (Serena instance `serena_backend`)
**Mode**: default (Target Branch `main`, no Target PR, no Bookend Type)

## Step 0 — Project Configuration

`claude-md-mock.md` contains Repository Registry (trustify-backend -> `serena_backend`,
path `./`), Jira Configuration (project key TC, Cloud ID, Feature issue type ID 10142, PR
field `customfield_10875`, GitHub Issue field `customfield_10747`) and Code Intelligence
(naming convention `mcp__<instance>__<tool>`). Validation passes.

## Steps 1–3 — Jira (simulated, not executed)

- Step 1: all required sections present (Repository, Target Branch, Description, Files to
  Modify/Create, Implementation Notes, Acceptance Criteria, Test Requirements,
  Dependencies). GitHub Issue field would be read from `customfield_10747`; if empty,
  no `Closes` line.
- Step 1.5: fetch comments, look for `[sdlc-workflow] Description digest:`; compare via
  `scripts/sha256-digest.py`; warn-and-proceed if absent.
- Step 2: Dependencies = None — nothing to verify.
- Step 3: assign to current user, transition to In Progress.

## Step 4 — Understand the code

- `get_symbols_overview` on `sbom/service/sbom.rs` and `sbom/endpoints/get.rs`.
- `find_symbol("SbomService", include_body=true)` — locate the existing method that
  fetches related advisories through the `sbom_advisory` join (pattern named in
  Implementation Notes).
- `find_symbol("SbomDetails")` in `sbom/model/details.rs`; `find_symbol("AdvisorySummary")`
  in `advisory/model/summary.rs` to confirm field names (`id`, `severity`, `title`, and
  whether a fix version is available).
- `find_symbol("SEVERITY_ORDER", include_body=true)` — see `symbol-search.md`.
- `find_referencing_symbols` on the `get` handler and `SbomDetails` to check callers.
- Read `CONVENTIONS.md` at repo root; extract CI check commands (and any OpenAPI
  generation command) for Step 9 check 14.
- Siblings for conventions: `advisory/service/advisory.rs`, `package/service/mod.rs`,
  `advisory/endpoints/get.rs`; tests `tests/api/sbom.rs`, `tests/api/advisory.rs`.
- Docs to note: `README.md`, `docs/api.md` (describes `GET /api/v2/sbom/{id}`).

Expected conventions (from repo-backend.md): handlers return `Result<T, AppError>` with
`.context()`; module layout `model/ + service/ + endpoints/`; integration tests hit a
real PostgreSQL DB and assert `assert_eq!(resp.status(), StatusCode::OK)`.

## Step 5 — Branch

```
git checkout main && git pull && git checkout -b TC-9210
```

## Step 6 — Changes per file

### Handling of `SEVERITY_ORDER` (key decision)

**Reuse the existing constant; never redeclare it.** Full analysis in `symbol-search.md`.

- Import in `sbom/service/sbom.rs`:
  `use crate::advisory::service::advisory::SEVERITY_ORDER;`
- `sbom` and `advisory` are in the same crate (`modules/fundamental`), so no new
  dependency. If the constant is currently private, change only its visibility to
  `pub(crate)` (Step 6 Reuse rule 2) — no value change. That edit to
  `advisory/service/advisory.rs` is outside Files to Modify and is listed for user
  approval at Step 9 check 1, and the export choice is recorded in the commit body / PR.
- Sort key helper (private, in `sbom.rs`):
  ```rust
  /// Returns the priority rank of a severity string per `SEVERITY_ORDER`
  /// (0 = most severe). Unknown or missing severities sort after "none".
  fn severity_rank(severity: Option<&str>) -> usize {
      severity
          .and_then(|s| SEVERITY_ORDER.iter().position(|o| o.eq_ignore_ascii_case(s)))
          .unwrap_or(SEVERITY_ORDER.len())
  }
  ```
  Case-insensitive match because the constant is lower-case; `Option` + fallback is the
  defensive guard for advisory data coming across the module boundary.
- Sorting uses `Vec::sort_by_key(|r| severity_rank(r.severity.as_deref()))`, which is a
  **stable** sort — advisories of equal severity keep their fetch order (Test
  Requirement 3). To make that order deterministic, the advisory fetch keeps/uses an
  explicit `ORDER BY advisory.id` (or the existing ordering from the sibling fetch).

### 1. `modules/fundamental/src/sbom/service/sbom.rs` (modify)

- Add the `SEVERITY_ORDER` import and `severity_rank` helper above.
- Add a documented `RemediationItem` struct:
  ```rust
  /// A single remediation entry for an SBOM: an affecting advisory and its fix.
  #[derive(Clone, Debug, Serialize, Deserialize, ToSchema, PartialEq, Eq)]
  pub struct RemediationItem {
      pub advisory_id: String,
      pub severity: Option<String>,
      pub title: Option<String>,
      pub fix_version: Option<String>,
  }
  ```
  (Field types confirmed against `AdvisorySummary`/entity in Step 4. Placed in the
  service file to stay within the listed scope; if conventions demand it live in
  `sbom/model/`, that is raised as a scope flag rather than done silently.)
- Add `SbomService::remediations(&self, sbom_id, tx) -> Result<Vec<RemediationItem>, AppError>`:
  reuse the existing related-advisory fetch pattern (join `sbom_advisory` -> `advisory`),
  map each row to `RemediationItem`, sort by `severity_rank`, return. Errors wrapped with
  `.context("fetching remediations for SBOM ...")`. Empty vec when there are no advisories.
- Doc comment on the new public method.

### 2. `modules/fundamental/src/sbom/endpoints/get.rs` (modify)

- In the `GET /api/v2/sbom/{id}` handler, after fetching the SBOM details, call
  `service.remediations(id, &tx).await?` and include the result as `remediations` in
  the response body.
- Response shape: `SbomDetails` gains `pub remediations: Vec<RemediationItem>`. This
  requires editing `sbom/model/details.rs`, which is **not listed** — options:
  (a) add the field in `details.rs` (scope flag, user approval at Step 9 check 1), or
  (b) wrap in the handler (`#[serde(flatten)] details` + `remediations`) inside `get.rs`.
  Prefer (a) for consistency with the module pattern, presented for approval. Update
  the `utoipa` annotation and regenerate the OpenAPI spec if CONVENTIONS.md has a
  generation command (generated artifact staged without separate approval).

### 3. `tests/api/sbom_remediation.rs` (create)

Follow `tests/api/sbom.rs` setup (test DB, ingest fixtures, call endpoint, assert
`StatusCode::OK`). Each test gets a `///` doc comment and Given/When/Then comments;
assertions are value-based (advisory IDs / severities), not length-only.

- `test_remediations_sorted_by_severity` — ingest advisories with severities
  low, critical, none, high, medium; assert the returned severity sequence equals
  `["critical", "high", "medium", "low", "none"]` and the advisory IDs match.
- `test_sbom_without_advisories_returns_empty_remediations` — assert
  `remediations == Vec::<RemediationItem>::new()` (field present, empty).
- `test_same_severity_preserves_stable_order` — three `high` advisories plus one
  `critical`; assert critical first, then the three highs in their deterministic
  fetch order (explicit expected ID list).
- Expected orders are written as literal lists — the test does not redefine a
  severity table.
- If the tests crate needs the file registered (e.g. `mod sbom_remediation;` or a
  `[[test]]` entry in `tests/Cargo.toml`), that is a scope flag for approval.
- Parameterization: only if siblings use `rstest`; the three tests differ in setup and
  assertions, so they remain individual tests.

### Documentation

No Documentation Updates section; `docs/api.md` describes the endpoint and would be
stale — flagged at Step 9 check 6 for approval rather than edited unilaterally.

## Step 8 — Acceptance Criteria mapping

| AC | Satisfied by |
|---|---|
| `remediations` field in GET /api/v2/sbom/{id} | get.rs + SbomDetails field |
| Sorted Critical > High > Medium > Low > None | `severity_rank` over `SEVERITY_ORDER`, test 1 |
| Uses existing `SEVERITY_ORDER`, no duplicate | import from advisory module; Step 9 check 5 grep shows a single definition |
| RemediationItem has advisory_id, severity, title, fix_version | struct definition |

## Step 9 — Self-verification (firing checks)

1. Scope containment — expected out-of-scope candidates: `sbom/model/details.rs`,
   possibly `advisory/service/advisory.rs` (visibility only), `tests/Cargo.toml`/test
   registration, `docs/api.md`. Each listed with reason for approval.
2. Untracked files — confirm only `tests/api/sbom_remediation.rs` is new.
3. Sensitive patterns — scan diff.
5. Duplication — grep `SEVERITY_ORDER` and the `"critical","high"` literal: exactly one
   definition.
6. Documentation currency — `docs/api.md` response shape.
10. Cross-section references — paths in plan match files touched.
11. Data-flow trace — DB `sbom_advisory` -> service `remediations()` -> handler ->
    JSON `remediations`.
13. Contract & sibling parity — error handling/`.context()` matches siblings; caller
    parity with existing advisory-fetch callers.
14. CI checks from CONVENTIONS.md (fallback `cargo fmt --check`, `cargo clippy`,
    `cargo build`).
15. Module tests (Rust) — resolve crates via `cargo metadata` (fundamental, tests) and
    run `cargo test -p <crate>` for each.

## Step 10 — Commit and PR

```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(sbom): add severity-sorted remediation list to SBOM details

Reuses SEVERITY_ORDER from the advisory service (made pub(crate) if it was private;
same crate, so no new dependency) instead of redefining it.

Implements TC-9210"
```

`gh pr create --base main` (fork-aware), body starts `Implements [TC-9210](<webUrl>)`,
plus `Closes owner/repo#N` if the GitHub Issue field is set; notes the reuse/export choice.

## Step 11 — Jira

Set `customfield_10875` to the PR URL (ADF inlineCard), comment with PR link, summary,
and deviations (any approved out-of-scope files), ending with the implement-task
footnote; transition to In Review.
