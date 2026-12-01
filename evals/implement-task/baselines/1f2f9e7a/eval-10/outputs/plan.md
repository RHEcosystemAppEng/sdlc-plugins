# Implementation Plan — TC-9208: Add package license summary endpoint with tests

## Step 0 – Project Configuration validation
CLAUDE.md (claude-md-mock.md) contains `# Project Configuration` with:
- Repository Registry: `trustify-backend` → Serena instance `serena_backend`, path `./` — PASS
- Jira Configuration: Project key TC, Cloud ID, Feature issue type ID 10142 — PASS
- Code Intelligence: tool naming `mcp__<serena-instance>__<tool>` — PASS

## Step 1 – Parsed task
- Repository: trustify-backend
- Target Branch: `main`
- Mode: **default** (no Target PR, no Bookend Type) → branch `TC-9208` from `main`, PR → `main`
- Dependencies: None (Step 2 is a no-op)
- GitHub Issue field `customfield_10747`: would be read from the issue; mock provides none → skipped
- All required sections present — no gaps.

## Step 1.5 / 2 / 3 (simulated, not executed)
- Would fetch comments and verify `[sdlc-workflow] Description digest:`; none available in the mock → warn and proceed.
- No dependencies to verify.
- Would assign to current user and transition to In Progress.

## Step 4 – Code understanding (via `serena_backend`, simulated)
- `get_symbols_overview` on `package/endpoints/mod.rs`, `package/endpoints/list.rs`, `package/model/mod.rs`, `package/model/summary.rs`, `package/service/mod.rs`
- `find_symbol include_body=true` on the list handler in `package/endpoints/list.rs` (pattern to follow) and on `PackageSummary` (existing `license` field)
- `get_symbols_overview` on `entity/src/package_license.rs`, `entity/src/sbom_package.rs`, `entity/src/sbom.rs` for the JOIN path sbom → sbom_package → package → package_license
- `find_symbol` on `AppError` in `common/src/error.rs` to confirm the NotFound variant and `.context()` usage
- `find_symbol` on the get-by-id handler in `sbom/endpoints/get.rs` to reuse its 404 handling for a missing SBOM
- `search_for_pattern` for existing license classification helpers (e.g. `permissive`, `copyleft`, `LicenseCategory`, `classify_license`) to avoid duplicating logic
- Read `CONVENTIONS.md` at repo root; extract CI check commands for Step 9 check 14
- Docs identified: `README.md`, `docs/api.md` (REST API reference), `CONVENTIONS.md`
- Sibling convention analysis: see `conventions.md`

## Step 5 – Branch
```
git checkout main && git pull && git checkout -b TC-9208
```

## Step 6 – Changes

### Files to Create

1. `modules/fundamental/src/package/model/license_summary.rs`
   - `/// License summary for an SBOM's packages, grouped by license category.`
     `pub struct LicenseSummary { pub permissive: LicenseCategorySummary, pub copyleft: LicenseCategorySummary, pub unknown: LicenseCategorySummary }`
   - `/// Count and deduplicated license identifiers for a single license category.`
     `pub struct LicenseCategorySummary { pub count: usize, pub licenses: Vec<String> }`
   - Derives matching siblings (`summary.rs`): `Serialize, Deserialize, Debug, Clone, PartialEq, Eq, Default`, plus `utoipa::ToSchema` if siblings use it for OpenAPI.
   - A documented constructor such as `LicenseSummary::from_licenses(impl IntoIterator<Item = String>) -> Self` that classifies each identifier, collects into a `BTreeSet` per category (deduplication + deterministic sorted output), and sets `count = licenses.len()` (count of unique identifiers, satisfying "duplicates counted only once").
   - Classification: a documented private `fn classify(license: &str) -> LicenseCategory` with a small explicit set of permissive (MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, ...) and copyleft (GPL-*, LGPL-*, AGPL-*, MPL-2.0, EPL-*, ...) SPDX identifiers; everything else (including empty / NOASSERTION) → unknown. Reuse an existing helper instead if Step 4 search finds one.

2. `modules/fundamental/src/package/endpoints/license_summary.rs`
   - `/// GET /api/v2/sbom/{id}/license-summary — returns license counts grouped by category for the SBOM's packages.`
     handler with the same signature shape as `list.rs` (State/DB extractor, `Path(id)`), returning `Result<Json<LicenseSummary>, AppError>`.
   - Logic: look up the SBOM by id; if absent → `AppError::NotFound` (404). Then query `package_license` JOINed via `sbom_package` → `package` filtered on `sbom_id`, selecting license identifiers; wrap DB errors with `.context("failed to fetch package licenses for SBOM")`.
   - Defensive handling: license column may be NULL/empty → treated as unknown (`.unwrap_or_default()`), never panics.
   - Build `LicenseSummary::from_licenses(...)` and return JSON. An SBOM with no packages yields all-zero counts and empty lists.
   - Add `#[utoipa::path(...)]` annotation if `list.rs` uses it.

3. `tests/api/package_license.rs` — see `test-plan.md`.

### Files to Modify

1. `modules/fundamental/src/package/endpoints/mod.rs`
   - `mod license_summary;` and register `.route("/api/v2/sbom/{id}/license-summary", get(license_summary::get))` in the existing route builder, matching how `list` is registered (including any caching layer config used by siblings).
2. `modules/fundamental/src/package/model/mod.rs`
   - Add `pub mod license_summary;` (and re-export if siblings re-export, e.g. `pub use license_summary::*;`).

### Scope flags (raised in Step 9 for user approval, NOT edited unilaterally)
- `modules/fundamental/src/package/service/mod.rs`: the module pattern is model/service/endpoints, and siblings put DB queries in the service (`PackageService`). The task does not list this file. Plan: keep the query in the handler file (in scope) unless the user approves adding a `PackageService::license_summary(sbom_id)` method — flagged as a convention-vs-scope question.
- `tests/Cargo.toml` / a tests `mod` file: if integration test files must be registered (e.g. `[[test]]` entry or `mod package_license;` in an aggregator), that is an unlisted edit → flagged.
- `docs/api.md`: new public endpoint makes the API reference stale → flagged (not in Files to Modify; no Documentation Updates section).
- OpenAPI spec: if `CONVENTIONS.md` documents an OpenAPI generation command, its regenerated artifact is staged without approval.
- Route path `/api/v2/sbom/{id}/...` lives under the sbom prefix but is registered in the package module; verify in Step 4 that the package router is mounted without a forced `/api/v2/package` prefix (otherwise `server/main.rs` change would be needed → flag).

## Step 7 – Tests
See `test-plan.md`. Skill quality rules override the sibling `.any()` / `count() > 0` assertion style (recorded in `conventions.md`).

## Step 8 – Acceptance criteria mapping
- Categorized counts → `LicenseSummary` + handler; test 1
- 404 on missing SBOM → explicit SBOM lookup + `AppError::NotFound`; test 2
- count + licenses per category → `LicenseCategorySummary`; tests 1 and 3
- Dedup within category → `BTreeSet`; test 4

## Step 9 – Self-verification checks that fire
1 Scope containment (flags above), 2 Untracked files, 3 Sensitive patterns, 5 Duplication (classification helper search), 6 Documentation currency (docs/api.md flag), 10 Cross-section references, 11 Data-flow trace (route → handler → query → model → JSON), 12 Query scope (query filtered by `sbom_id`, no unbounded scan), 13 Contract & sibling parity (matches `list.rs` / `sbom/get.rs` error and 404 handling), 14 CI checks from CONVENTIONS.md (else `cargo fmt --check`, `cargo clippy`, build), 15 Module tests (Rust) — resolve crates via `cargo metadata` and run `cargo test -p <fundamental crate>` and `-p <tests crate>`.

## Step 10 – Commit / PR
```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(package): add SBOM license summary endpoint

Adds GET /api/v2/sbom/{id}/license-summary returning deduplicated license
identifiers and counts grouped into permissive, copyleft and unknown.

Implements TC-9208"
```
PR: `gh pr create --base main` (or fork form if `upstream` exists), body starts with `Implements [TC-9208](<webUrl>)`; notes the assertion-style deviation from siblings and any scope decisions.

## Step 11 – Jira
Set `customfield_10875` to the PR URL (ADF inlineCard), comment with PR link, summary, deviations (value-based assertions instead of sibling existence checks) and the implement-task footnote; transition to In Review.
