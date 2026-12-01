# Implementation Plan – TC-9201: Add advisory severity aggregation service and endpoint

## Step 0 – Project Configuration validation
claude-md-mock.md contains `# Project Configuration` with:
- Repository Registry: `trustify-backend` | Rust backend service | `serena_backend` | `./` - PASS
- Jira Configuration: Project key TC, Cloud ID, Feature issue type ID 10142 (plus PR field `customfield_10875`, GitHub Issue field `customfield_10747`) - PASS
- Code Intelligence: tool naming `mcp__<serena-instance>__<tool>`, instance `serena_backend` (rust-analyzer) - PASS

## Step 1 – Parsed task
- Repository: trustify-backend
- Target Branch: `main`
- Mode: **default** (no Target PR, no Bookend Type) -> branch `TC-9201` from `main`, PR -> `main`, Jira -> In Review
- All required sections present (Repository, Target Branch, Description, Files to Modify/Create, API Changes, Implementation Notes, Acceptance Criteria, Test Requirements, Dependencies).
- GitHub Issue field `customfield_10747`: would be read from the issue; mock has no value -> skip `Closes` line.
- webUrl: `https://redhat.atlassian.net/browse/TC-9201` (would be captured from the API response).

## Step 1.5 – Description integrity
Would fetch comments and look for `[sdlc-workflow] Description digest:`; mock data has none -> warn "No description digest found — skipping integrity check" and proceed.

## Step 2 – Dependencies
"Depends on: None" -> nothing to verify.

## Step 3 – Jira (not executed in eval)
Would call `jira.user_info()`, assign TC-9201 to the current user, transition to In Progress.

## Step 4 – Understand the code
Via `mcp__serena_backend__*`:
- `get_symbols_overview` on `advisory/service/advisory.rs`, `advisory/endpoints/mod.rs`, `advisory/endpoints/get.rs`, `advisory/model/mod.rs`, `advisory/model/summary.rs`.
- `find_symbol AdvisoryService/fetch include_body=true` for the method pattern; `find_symbol AdvisorySummary` for the `severity` field type.
- `find_symbol` on `entity/src/sbom_advisory.rs` (columns `sbom_id`, `advisory_id`) and `entity/src/advisory.rs`.
- `find_symbol SbomService/fetch` to reuse the SBOM existence check for 404 parity.
- `search_for_pattern "Router::new\(\)"` to confirm the route registration pattern and how the advisory router is mounted (nested under `/api/v2/advisory` vs merged at root).
- Reuse search: `search_for_pattern "severity"` / `"Severity"` / `"SEVERITY_ORDER"` for an existing severity enum or level constants to reuse in counting.
- Documentation identified: `README.md`, `CONVENTIONS.md`, `docs/api.md` (REST API reference), `docs/architecture.md`.
- Conventions: see `conventions.md`.

### Flags raised during Step 4 (would be presented to the user)
1. **Route path vs registration location (cross-section reference)**: the endpoint path is `/api/v2/sbom/{id}/advisory-summary` (SBOM namespace), but Files to Modify says to register it in `advisory/endpoints/mod.rs`, whose router serves `/api/v2/advisory`. Plan: register it in the advisory router as the task says, using the full absolute path, **if** the advisory router is merged at the root (`Router::merge`). If the advisory router is `nest`ed under `/api/v2/advisory`, the route would resolve to `/api/v2/advisory/api/v2/sbom/...` - in that case stop and ask the user whether to register in `sbom/endpoints/mod.rs` instead (that file is out of scope).
2. **`total` semantics**: the task says `total` but does not say whether advisories with missing/unknown severity count. Plan: `total` = number of unique advisories linked to the SBOM that fall in the four levels, i.e. `critical + high + medium + low`, so the response is internally consistent; advisories with null/unrecognized severity are excluded from all counts. Confirm with user.
3. **`server/src/main.rs`** is listed in Files to Modify with "no changes needed" - it will NOT be touched.
4. **Integration test registration**: `tests/api/` has no visible `mod.rs`/`main.rs`; if `tests/Cargo.toml` uses explicit `[[test]]` entries or a `tests/api/main.rs` with `mod` declarations, adding `advisory_summary.rs` requires an edit to that file - outside the listed scope, so it becomes a Step 9 scope flag for user approval.

## Step 5 – Branch (default mode)
```
git checkout main
git pull
git checkout -b TC-9201
```

## Step 6 – Files to modify / create

| # | File | Action | Summary | Detail |
|---|---|---|---|---|
| 1 | `modules/fundamental/src/advisory/model/severity_summary.rs` | Create | `SeveritySummary { critical, high, medium, low, total }` response struct (serde + ToSchema, `Default` so all levels default to 0) | `file-1-model-severity-summary.md` |
| 2 | `modules/fundamental/src/advisory/model/mod.rs` | Modify | add `pub mod severity_summary;` | `file-2-model-mod.md` |
| 3 | `modules/fundamental/src/advisory/service/advisory.rs` | Modify | add `AdvisoryService::severity_summary(&self, sbom_id: Id, tx: &Transactional<'_>) -> Result<Option<SeveritySummary>, Error>` - SBOM existence check, single aggregate query over `sbom_advisory` join with `COUNT(DISTINCT advisory.id)` grouped by severity | `file-3-service-advisory.md` |
| 4 | `modules/fundamental/src/advisory/endpoints/severity_summary.rs` | Create | GET handler: `Path<Id>` -> service -> `Json<SeveritySummary>`; `None` -> `AppError::NotFound` (404) with `.context()` on errors | `file-4-endpoint-severity-summary.md` |
| 5 | `modules/fundamental/src/advisory/endpoints/mod.rs` | Modify | `mod severity_summary;` + `.route("/api/v2/sbom/{id}/advisory-summary", get(severity_summary::get))` | `file-5-endpoints-mod.md` |
| 6 | `tests/api/advisory_summary.rs` | Create | 4 integration tests (known counts, 404, all zeros, dedup) | `file-6-tests-advisory-summary.md` |
| - | `server/src/main.rs` | No change | routes auto-mount via module registration | - |

Reuse decisions:
- SBOM existence: reuse the same lookup used by `SbomService::fetch` / `entity::sbom::Entity::find_by_id` so 404 behavior matches existing SBOM endpoints.
- Severity levels: reuse an existing severity enum/constant if Step 4 search finds one (e.g. on `AdvisorySummary.severity`); otherwise match on case-insensitive string locally within `severity_summary` (truly local logic).
- No new query helper - aggregation is a single SeaORM select; `common/src/db/query.rs` pagination/filtering is not applicable.

Documentation impact: no Documentation Updates section; no doc files are listed in scope. `docs/api.md` (REST API reference) likely needs the new endpoint - recorded as a Step 9 scope flag, not edited. If CONVENTIONS.md lists an OpenAPI generation command, its regenerated spec is staged (allowed without approval).

## Step 7 – Tests
`tests/api/advisory_summary.rs` with four individual tests (setup differs per case, so no parameterization; siblings do not use rstest). Each has a `///` doc comment and Given/When/Then sections; bodies are deserialized and compared with `assert_eq!` against a full expected `SeveritySummary` (value-based).

## Step 8 – Acceptance Criteria verification
| Criterion | How satisfied |
|---|---|
| GET returns `{critical, high, medium, low, total}` | `SeveritySummary` serializes exactly these five fields; test 1 asserts full body |
| 404 for non-existent SBOM | service returns `Ok(None)` when SBOM row missing; handler maps to `AppError::NotFound`; test 2 |
| Unique advisories only | `COUNT(DISTINCT advisory.id)` in the aggregate query; test 4 inserts duplicate links |
| Levels default to 0 | `#[derive(Default)]` + only matched groups overwrite; test 3 asserts `SeveritySummary::default()` |
| < 200ms for 500 advisories | single DB-side `GROUP BY` query (no N+1, no loading rows into memory); uses indexed `sbom_advisory.sbom_id`. Would verify by timing test 1 seeded with 500 advisories locally; not asserted in CI to avoid flakiness |

## Step 9 – Self-verification (expected results)
| # | Check | Result |
|---|---|---|
| 1 | Scope containment | PASS for the 6 listed files; FLAGGED if a test-registration file (`tests/Cargo.toml` / `tests/api/main.rs`) must change - ask approval |
| 2 | Untracked files | New files are all listed in Files to Create - PASS |
| 3 | Sensitive patterns | `git diff HEAD` and `git diff --cached` grep - expected PASS |
| 5 | Duplication | search for existing severity aggregation/counting helpers - PASS if none found |
| 6 | Documentation currency | FLAGGED: `docs/api.md` should list `GET /api/v2/sbom/{id}/advisory-summary`; outside scope - ask user |
| 10 | Cross-section references | FLAGGED: route path in SBOM namespace vs registration in advisory `endpoints/mod.rs` (see Step 4 flag 1); model/service/endpoint paths otherwise consistent |
| 11 | Data-flow trace | Request `GET /api/v2/sbom/{id}/advisory-summary` -> `Path<Id>` -> `AdvisoryService::severity_summary` -> SBOM existence check -> aggregate query on `sbom_advisory` JOIN `advisory` -> `SeveritySummary` -> `Json` 200 / 404. Complete - PASS |
| 12 | Query scope | Query filtered by `sbom_advisory.sbom_id = ?` at DB level, aggregated server-side - PASS |
| 13 | Contract & sibling parity | Contract: handler returns `Result<_, AppError>` (IntoResponse). Sibling parity: same `.context()` wrapping, same `Transactional` param, same cache middleware as `get.rs` if present. Cross-module entity: read-only on `sbom_advisory` - N/A writes. Caller-site: service invoked same way as `fetch` in `get.rs` - PASS |
| 14 | CI checks | run commands from CONVENTIONS.md (fmt, clippy, test); hard stop on failure |
| 15 | Module tests (Rust) | `cargo metadata` -> crates for `modules/fundamental` and `tests`; `cargo test -p <fundamental-crate>` and `cargo test -p <tests-crate>` |
| 16 | Validated-value override | N/A - no validated/security value added |

(Checks 4, 7, 8, 9 do not fire.)

## Step 10 – Commit and PR
Commit:
```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(advisory): add SBOM advisory severity summary endpoint

Add AdvisoryService::severity_summary, which aggregates unique advisories
linked to an SBOM (via the sbom_advisory join table) into counts per
severity level, and expose it as GET /api/v2/sbom/{id}/advisory-summary
returning { critical, high, medium, low, total }. Returns 404 when the
SBOM does not exist; levels with no advisories default to 0. Counting is
done in a single GROUP BY query with COUNT(DISTINCT advisory.id).

Implements TC-9201"
```
Fork detection via `git remote get-url upstream`; then
`gh pr create --base main --title "feat(advisory): add SBOM advisory severity summary endpoint" --body ...`
PR body includes `Implements [TC-9201](https://redhat.atlassian.net/browse/TC-9201)`, summary, test list, and the flagged decisions (route registration, `total` semantics). No `Closes` line (GitHub Issue field empty in mock).

## Step 11 – Jira (not executed in eval)
- Set `customfield_10875` to the PR URL as ADF `inlineCard`.
- Comment: PR link, summary of changes, deviations (route registration/`total` decisions, docs/api.md flag), ending with the implement-task comment footnote.
- Transition TC-9201 -> In Review.
