## Repository
trustify-backend

## Target Branch
main

## Description
Introduce a configurable license compliance policy for TC-9004 (Add license compliance report endpoint). The policy is stored as a JSON config file in the repository and loaded by a small policy module in the `sbom` domain. The policy declares which licenses are allowed (and optionally which are explicitly denied) so the license report (Task 2) can flag each license group as compliant or non-compliant. This is a prerequisite for the report service and endpoint.

Because the report is consumed by CI/CD compliance gates (Feature UC-2: "Pipeline fails the build if non-compliant licenses are found"), the policy must fail closed: a missing, unreadable, or malformed policy must produce an error, never an implicit "everything is compliant" result.

## Files to Modify
- `modules/fundamental/src/sbom/model/mod.rs` — declare and re-export the new `license_policy` module

## Files to Create
- `license-policy.json` — default license policy (JSON) at the repository root, e.g. `{ "allowed": ["MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC"], "denied": ["GPL-3.0-only", "AGPL-3.0-only"] }` using SPDX identifiers
- `modules/fundamental/src/sbom/model/license_policy.rs` — `LicensePolicy` struct (serde `Deserialize`), loader that reads the policy file path, and `LicensePolicy::is_compliant(&self, license: &str) -> bool` evaluation

## Implementation Notes
- Follow the domain module layout `model/ + service/ + endpoints/` used by `modules/fundamental/src/sbom/` — the policy type belongs in `modules/fundamental/src/sbom/model/` next to `summary.rs` (`SbomSummary`) and `details.rs` (`SbomDetails`).
- Loading errors must be surfaced as `AppError` (see `common/src/error.rs`) with `.context()` wrapping, e.g. `.context("failed to load license policy")`. Do not fall back to a permissive default when the file is absent or invalid.
- Evaluation semantics (fail-closed):
  - A license in `denied` is non-compliant.
  - A license not present in `allowed` is non-compliant (allow-list semantics).
  - A missing/empty/unknown license string (e.g. `""`, `NOASSERTION`, `NONE`) is non-compliant.
- Match on SPDX identifiers (case-insensitive comparison is acceptable); compound expressions (e.g. `MIT OR Apache-2.0`) may be treated as compliant only if every alternative's evaluation rule is documented in code comments — keep it simple: treat an `OR` expression as compliant if any operand is allowed, and an `AND` expression as compliant only if all operands are allowed.
- The policy file path should be configurable (e.g. via a server CLI/env option wired in `server/src/main.rs` in Task 3), defaulting to `license-policy.json`.
- Per CONVENTIONS.md §Error handling: all fallible functions return `Result<T, AppError>` and wrap errors with `.context()`.
  Applies: task modifies modules/fundamental/src/sbom/model/license_policy.rs matching the convention's Rust handler/service `.rs` scope.
  Reference: `common/src/error.rs` (`AppError`, implements `IntoResponse`).
- Per CONVENTIONS.md §Module pattern: place the new type inside the domain's `model/` directory and re-export it from `model/mod.rs`.
  Applies: task modifies modules/fundamental/src/sbom/model/mod.rs matching the convention's domain module directory scope.
  Reference: `modules/fundamental/src/sbom/model/summary.rs`.
- Constraints (docs/constraints.md): commits must follow Conventional Commits, reference the Jira task in the footer, and include an `Assisted-by:` trailer (§2.1–2.3); the PR must target `main` via `gh pr create --base main` and its link must be posted on the Jira task (§3.2, §3.3); changes must stay within Files to Modify/Create, inspect code before modifying, reuse existing utilities, and not duplicate functionality (§5.1–5.4); implement-task must keep scope to this task (§1.4) and inspect code first (§1.5).

## Reuse Candidates
- `common/src/error.rs::AppError` — shared error type; use for policy load/parse failures
- `modules/fundamental/src/package/model/summary.rs::PackageSummary` — already carries the `license` field; the policy evaluates the same license string representation

## Acceptance Criteria
- [ ] `license-policy.json` exists at the repository root with SPDX identifiers for allowed and denied licenses
- [ ] `LicensePolicy` can be loaded from a file path and deserialized from JSON
- [ ] Loading a missing or malformed policy file returns an `AppError` (fail closed) rather than a default permissive policy
- [ ] `is_compliant` returns `false` for licenses in `denied`, for licenses not in `allowed`, and for empty/unknown licenses (`""`, `NOASSERTION`, `NONE`)
- [ ] `is_compliant` returns `true` for licenses in `allowed`

## Test Requirements
- [ ] Unit test: valid policy JSON deserializes and allowed license evaluates compliant
- [ ] Unit test: denied license evaluates non-compliant
- [ ] Unit test: license absent from the allow-list evaluates non-compliant
- [ ] Unit test (fail-closed): empty / `NOASSERTION` license evaluates non-compliant
- [ ] Unit test (fail-closed): loading a non-existent path and a malformed JSON file both return an error
- [ ] Unit test: `OR` / `AND` SPDX expressions evaluate per the documented rules

## Verification Commands
- `cargo test -p trustify-module-fundamental license_policy` — all policy tests pass

## Dependencies
- None
