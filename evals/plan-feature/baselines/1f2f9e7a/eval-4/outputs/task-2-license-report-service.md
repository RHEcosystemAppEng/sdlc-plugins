## Repository
trustify-backend

## Target Branch
main

## Description
Implement the license report aggregation for TC-9004. Given an SBOM ID, the service collects every package in the SBOM — including transitive dependencies (walk the full dependency tree) — resolves each package's license(s) from the existing package-license data, groups packages by license, and flags each group as compliant or non-compliant using the `LicensePolicy` from Task 1. No new database tables are introduced; data is aggregated from the existing `sbom_package`, `package`, and `package_license` entities.

## Files to Modify
- `modules/fundamental/src/sbom/model/mod.rs` — declare and re-export the `license_report` model module
- `modules/fundamental/src/sbom/service/mod.rs` — declare the `license_report` service module
- `modules/fundamental/src/sbom/service/sbom.rs` — add `SbomService::license_report(id, &LicensePolicy, &db)` entry point delegating to the aggregation logic

## Files to Create
- `modules/fundamental/src/sbom/model/license_report.rs` — response types `LicenseReport { groups: Vec<LicenseGroup> }` and `LicenseGroup { license: String, packages: Vec<PackageSummary>, compliant: bool }` (serde `Serialize`, utoipa schema if used by siblings)
- `modules/fundamental/src/sbom/service/license_report.rs` — aggregation: transitive package collection, license lookup, grouping, policy evaluation

## Implementation Notes
- Data sources (SeaORM entities): `entity/src/sbom.rs` (SBOM), `entity/src/sbom_package.rs` (SBOM-Package join), `entity/src/package.rs` (Package), `entity/src/package_license.rs` (Package-License mapping). Use joins/batched queries rather than per-package queries to meet the NFR p95 < 500ms for SBOMs with up to 1000 packages.
- Transitive dependencies: collect the full dependency closure for the SBOM. Inspect how `modules/ingestor/src/graph/sbom/mod.rs` ("parse, store, link packages") persists package relationships and walk them iteratively (or via a recursive CTE) with a visited set to avoid cycles and duplicates. Confirm at implementation time where the dependency edges are stored; if they are only represented through `sbom_package`, document that and include every package linked to the SBOM.
- Grouping: one `LicenseGroup` per distinct license string; a package with multiple licenses appears in each relevant group. Packages with no license record must be placed in an explicit group (e.g. `license: "NOASSERTION"`) evaluated by the policy — which yields `compliant: false` (fail closed) — never silently dropped.
- Not-found SBOM: return the not-found `AppError` variant from `common/src/error.rs` (mirror `SbomService::fetch` behavior in `modules/fundamental/src/sbom/service/sbom.rs`), not an empty report.
- Ordering: sort groups deterministically (non-compliant first, then by license name) so CI consumers and tests get stable output.
- Per CONVENTIONS.md §Module pattern: model types go in `sbom/model/`, business logic in `sbom/service/`, wired via the respective `mod.rs`.
  Applies: task modifies modules/fundamental/src/sbom/service/mod.rs matching the convention's domain module directory scope.
  Reference: `modules/fundamental/src/sbom/service/sbom.rs` (`SbomService`).
- Per CONVENTIONS.md §Error handling: service functions return `Result<T, AppError>` with `.context()` wrapping on DB calls.
  Applies: task modifies modules/fundamental/src/sbom/service/sbom.rs matching the convention's Rust handler/service `.rs` scope.
  Reference: `common/src/error.rs`.
- Per CONVENTIONS.md §Query helpers: reuse shared query helpers from `common/src/db/query.rs` for filtering instead of hand-rolled SQL fragments where applicable.
  Applies: task creates modules/fundamental/src/sbom/service/license_report.rs matching the convention's database-access `.rs` scope.
  Reference: `common/src/db/query.rs`.
- Constraints (docs/constraints.md): Conventional Commits with Jira footer and `Assisted-by:` trailer (§2.1–2.3); PR with `--base main`, link posted on the Jira task (§3.2, §3.3); stay within listed files, inspect before modifying, reuse rather than duplicate, trace the data flow end to end (§5.1–5.4, §5.6); filter the query scope to the requested SBOM at the data source rather than loading all packages (§5.14); scope limited to this task (§1.4, §1.5).

## Reuse Candidates
- `modules/fundamental/src/sbom/service/sbom.rs::SbomService` — existing fetch logic for SBOM existence check and DB access pattern
- `modules/fundamental/src/package/service/mod.rs::PackageService` — existing package fetch/list queries; reuse for loading package rows instead of duplicating queries
- `modules/fundamental/src/package/model/summary.rs::PackageSummary` — reuse as the package representation inside `LicenseGroup.packages`
- `common/src/db/query.rs` — shared filtering helpers
- `modules/fundamental/src/sbom/model/license_policy.rs::LicensePolicy` (from Task 1) — compliance evaluation

## Acceptance Criteria
- [ ] `SbomService::license_report` returns a `LicenseReport` whose `groups` contain one entry per distinct license with its packages and a `compliant` flag
- [ ] Packages reached only through transitive dependencies are included in the report
- [ ] Dependency cycles do not cause infinite loops or duplicate package entries
- [ ] Packages without license data appear in a `NOASSERTION` group with `compliant: false` (fail closed) and are never omitted
- [ ] A non-existent SBOM ID returns a not-found error, not an empty report
- [ ] No new database tables or migrations are introduced

## Test Requirements
- [ ] Service test: SBOM with direct packages under allowed and denied licenses produces correctly grouped, correctly flagged output
- [ ] Service test: transitive dependency packages are included in the correct license groups
- [ ] Service test: cyclic dependency graph terminates and lists each package once per license
- [ ] Service test (fail-closed): package with no license record is reported in a non-compliant `NOASSERTION` group
- [ ] Service test: unknown SBOM ID yields not-found error

## Verification Commands
- `cargo test -p trustify-module-fundamental license_report` — all service tests pass

## Dependencies
- Depends on: Task 1 — Add configurable license compliance policy
