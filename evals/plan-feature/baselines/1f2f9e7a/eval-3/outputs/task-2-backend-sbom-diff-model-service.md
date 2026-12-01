# Task 2 — Add SBOM comparison diff model and service logic

**Summary:** TC-9003: Add SBOM comparison diff model and SbomService::compare
**Issue type:** Task
**Labels:** ai-generated-jira
**Priority:** Critical (inherited from TC-9003)
**Fix Versions:** RHTPA 1.5.0 (inherited from TC-9003)
**Parent:** none (no Epic-level type discovered)

---

## Repository
trustify-backend

## Target Branch
TC-9003

## Description
Implement the domain logic that computes a structured diff between two SBOMs, as required by TC-9003 ("SBOM comparison view"). Given a `left` and `right` SBOM ID, the service returns six categories of change: added packages, removed packages, version changes, new vulnerabilities, resolved vulnerabilities, and license changes.

Per the feature's non-functional requirements, the diff is computed on-the-fly from existing package, license, and advisory data — **no new database tables or migrations**. The service must meet p95 < 1s for SBOMs with up to 2000 packages each.

This task produces the model and service only; the HTTP endpoint is Task 3.

## Files to Modify
- `modules/fundamental/src/sbom/model/mod.rs` — declare and re-export the new `compare` model module
- `modules/fundamental/src/sbom/service/sbom.rs` — add `SbomService::compare(left_id, right_id, ...)` that loads both SBOMs' packages/licenses/advisories and computes the diff

## Files to Create
- `modules/fundamental/src/sbom/model/compare.rs` — `SbomComparison` response struct plus item structs: `AddedPackage`/`RemovedPackage` (shared `PackageDiffEntry` is acceptable), `VersionChange`, `NewVulnerability`, `ResolvedVulnerability`, `LicenseChange`, and a `VersionDirection` enum (`upgrade` / `downgrade`)

## Implementation Notes
**Response contract (must match the Figma-agreed shape exactly, snake_case JSON field names):**

```json
{
  "added_packages":   [{ "name": "string", "version": "string", "license": "string", "advisory_count": 0 }],
  "removed_packages": [{ "name": "string", "version": "string", "license": "string", "advisory_count": 0 }],
  "version_changes":  [{ "name": "string", "left_version": "string", "right_version": "string", "direction": "upgrade|downgrade" }],
  "new_vulnerabilities":      [{ "advisory_id": "string", "severity": "critical|high|medium|low", "title": "string", "affected_package": "string" }],
  "resolved_vulnerabilities": [{ "advisory_id": "string", "severity": "string", "title": "string", "previously_affected_package": "string" }],
  "license_changes":  [{ "name": "string", "left_license": "string", "right_license": "string" }]
}
```

Derive `serde::Serialize` (and `utoipa::ToSchema` if the sibling models `SbomSummary` / `SbomDetails` do) and use `#[serde(rename_all = "snake_case")]` on `VersionDirection` so it serializes as `"upgrade"` / `"downgrade"`.

**Data sources (existing SeaORM entities — no schema changes):**
- `entity/src/sbom.rs` — verify both SBOM IDs exist
- `entity/src/sbom_package.rs` + `entity/src/package.rs` — packages per SBOM (name, version)
- `entity/src/package_license.rs` — license per package
- `entity/src/sbom_advisory.rs` + `entity/src/advisory.rs` — advisories linked to each SBOM, with severity (see `AdvisorySummary.severity` in `modules/fundamental/src/advisory/model/summary.rs`)

**Algorithm (in-memory diff, bounded query count):**
1. Issue a fixed number of queries per side (packages+licenses, advisories) — never one query per package (N+1) — to stay within p95 < 1s at 2000 packages.
2. Build `HashMap<package_name, (version, license, advisory_count)>` for left and right.
3. Added = keys only in right; Removed = keys only in left; Version change = key in both with different version; License change = key in both with different license (a package may appear in both version_changes and license_changes).
4. Direction: compare versions semantically (semver where parseable); fall back to a documented lexical/segment-wise comparison for non-semver versions. Do not emit a third value — the contract only allows `upgrade` / `downgrade`.
5. New vulnerabilities = advisory IDs linked to right but not left; Resolved = advisory IDs linked to left but not right. Populate `affected_package` / `previously_affected_package` from the package the advisory is correlated with in that SBOM.
6. Return stable, deterministic ordering (e.g., sort by name / advisory_id) so tests and the UI are reproducible.

**Fail-closed behaviour:** if either SBOM ID does not exist, return an `AppError` not-found error — never an empty `SbomComparison` (an empty diff for a missing SBOM would look like "no changes" and silently mislead compliance users).

Per CONVENTIONS.md §Module pattern: place the new struct under the sbom module's `model/` and the logic under `service/`, mirroring `model/summary.rs` / `service/sbom.rs`.
Applies: task modifies `modules/fundamental/src/sbom/service/sbom.rs` and creates `modules/fundamental/src/sbom/model/compare.rs` matching the convention's `model/ + service/ + endpoints/` module directory scope.

Per CONVENTIONS.md §Error handling: return `Result<SbomComparison, AppError>` and wrap DB errors with `.context()`; use the `AppError` variants from `common/src/error.rs`.
Applies: task modifies `modules/fundamental/src/sbom/service/sbom.rs` matching the convention's Rust (`.rs`) handler/service scope.

Per CONVENTIONS.md §Query helpers: reuse filtering helpers from `common/src/db/query.rs` where they fit rather than hand-writing equivalent query fragments.
Applies: task modifies `modules/fundamental/src/sbom/service/sbom.rs` matching the convention's Rust (`.rs`) database query scope.

**Project constraints (docs/constraints.md):**
- §1 Skill scope: implement-task must keep changes scoped to this task and inspect code before modifying it (1.4, 1.5).
- §2 Commits: Conventional Commits, `Implements TC-<task-key>` footer, `Assisted-by:` trailer (2.1–2.3).
- §3 PRs: `gh pr create --base TC-9003`; post the PR link on the Jira task (3.2, 3.3).
- §5 Code changes: only the files listed here; reuse existing helpers; trace data flow end-to-end; compare with sibling services for parity in error handling (5.1–5.8).

## Reuse Candidates
- `modules/fundamental/src/sbom/service/sbom.rs::SbomService` — existing fetch logic for a single SBOM; reuse its SBOM lookup/not-found handling for both sides
- `modules/fundamental/src/package/service/mod.rs::PackageService` — existing package fetch/list queries (joins to license) to reuse for per-SBOM package loading
- `modules/fundamental/src/advisory/service/advisory.rs::AdvisoryService` — existing advisory fetch/list/search queries, including severity
- `modules/fundamental/src/package/model/summary.rs::PackageSummary` — already carries the `license` field; map from it rather than redefining package fields
- `modules/fundamental/src/advisory/model/summary.rs::AdvisorySummary` — carries `severity`; reuse its severity type for the diff entries
- `common/src/db/query.rs` — shared query builder helpers
- `common/src/error.rs::AppError` — error enum implementing `IntoResponse`

## Acceptance Criteria
- [ ] `SbomComparison` serializes to exactly the six top-level keys and item field names in the contract above
- [ ] Packages only in the right SBOM appear in `added_packages`; packages only in the left appear in `removed_packages`
- [ ] Packages present in both with differing versions appear in `version_changes` with correct `direction`
- [ ] Advisories linked only to the right SBOM appear in `new_vulnerabilities`; only to the left in `resolved_vulnerabilities`
- [ ] Packages whose license differs appear in `license_changes`
- [ ] Comparing an SBOM with itself returns six empty arrays
- [ ] A non-existent `left` or `right` SBOM ID returns a not-found `AppError`, never an empty diff
- [ ] No migration or new entity is added
- [ ] Number of DB queries is constant with respect to package count (no N+1)

## Test Requirements
- [ ] Unit tests for the pure diff function covering each of the six categories with hand-built left/right inputs
- [ ] Unit test: identical inputs produce an empty diff
- [ ] Unit tests for version direction: semver upgrade, semver downgrade, non-semver fallback
- [ ] Unit test: package with both version and license change appears in both categories
- [ ] Service-level test against the PostgreSQL test database: non-existent SBOM ID yields not-found error (fail-closed), not an empty `SbomComparison`

## Verification Commands
- `cargo test -p trustify-module-fundamental compare` — new diff tests pass
- `cargo clippy --all-targets -- -D warnings` — no new warnings

## Dependencies
- Depends on: Task 1 — Create feature branch TC-9003 from main
