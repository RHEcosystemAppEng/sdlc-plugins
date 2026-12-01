# Implementation Plan — TC-9211

**Summary:** Add vulnerability summary extractor for advisory digest emails
**Repository:** trustify-backend (Serena instance: `serena_backend`)
**Target Branch:** `main`
**Mode:** default. There is no Target PR and no Bookend Type, so all of Steps 1–11 apply. Branch `TC-9211` is created from `main`, and the PR targets `main`.

---

## Step 0 – Project Configuration validation

`claude-md-mock.md` has all three required sections:
- Repository Registry: `trustify-backend`, Serena `serena_backend`, path `./`.
- Jira Configuration: Project key TC, Cloud ID, Feature issue type ID 10142, PR field `customfield_10875`, GitHub Issue field `customfield_10747`.
- Code Intelligence: the `mcp__<serena-instance>__<tool>` naming convention, with instance `serena_backend` (rust-analyzer).

Validation passes, so execution continues.

## Step 1 – Parse task

The task has every required section: Repository, Target Branch, Description, Files to Modify, Files to Create, Implementation Notes, Acceptance Criteria, Test Requirements and Dependencies. It has no API Changes section. That is fine because this is a service method, not a new endpoint.
- **Dependencies:** none, so Step 2 is a no-op.
- **GitHub Issue field** (`customfield_10747`): this would be read from the issue. The mock does not supply it, so no `Closes` line is added.
- **Step 1.5 digest:** no digest comment is available in the mock data. Log the warning "No description digest found — skipping integrity check" and proceed.
- **Step 3 (simulated):** assign the issue to the current user and move it to In Progress.

## Step 4 – Understand the code (simulated with Serena calls)

| Purpose | Call |
|---|---|
| Structure of service file | `mcp__serena_backend__get_symbols_overview("modules/fundamental/src/advisory/service/advisory.rs")` |
| Existing method pattern | `mcp__serena_backend__find_symbol("AdvisoryService", include_body=true, depth=1)` |
| Upstream type shape | `mcp__serena_backend__find_symbol("AdvisoryIngestResult", include_body=true)` in `modules/ingestor/src/service/mod.rs` |
| Nested type shape | `mcp__serena_backend__find_symbol("AffectedPackage", include_body=true)` |
| Model registration pattern | `get_symbols_overview("modules/fundamental/src/advisory/model/mod.rs")`, plus siblings `summary.rs` and `details.rs` |
| Crate dependency check | `search_for_pattern("ingestor", relative_path="modules/fundamental/Cargo.toml")` |
| Test conventions | `get_symbols_overview("tests/api/advisory.rs")`, `tests/api/sbom.rs` |
| Conventions / CI commands | Read `CONVENTIONS.md` at repo root and record its CI check commands for Step 9 check 14 |
| Reuse search | `search_for_pattern("unwrap_or_default\|VulnerabilitySummary\|severity_breakdown")` to look for an existing summary struct or helper before writing a new one |

**Docs to note:** `README.md`, `docs/api.md` and `docs/architecture.md`. No public endpoint changes, so these docs are unlikely to need updates. Step 9 check 6 still re-checks them.

**Discovered conventions (binding for Steps 6 and 7):**
- **Errors:** service methods return `Result<T, AppError>` (from `common/src/error.rs`) and use `.context()` wrapping.
- **Module layout:** domain code is split into `model/` + `service/` + `endpoints/`. Each model struct gets its own file and is registered in `model/mod.rs`.
- **Model structs:** they derive `Serialize`/`Deserialize`, `Debug`, `Clone`, `PartialEq` (and `utoipa::ToSchema` if siblings do). Match `AdvisorySummary` in `summary.rs`.
- **Tests:** integration tests live in `tests/api/<area>.rs` and use the `assert_eq!` style.

## Step 5 – Branch (simulated)

```
git checkout main && git pull && git checkout -b TC-9211
```

---

## Step 6 – Changes

### File 1 (CREATE): `modules/fundamental/src/advisory/model/vulnerability_summary.rs`

This file holds the new output struct, which has no optional fields:

```rust
use std::collections::HashMap;
use serde::{Deserialize, Serialize};

/// Digest of an advisory's vulnerability data, used to render advisory email notifications.
///
/// Every field is always populated. Data missing from the source
/// `AdvisoryIngestResult` becomes an empty or zero value.
#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct VulnerabilitySummary {
    /// Number of CVE identifiers; always equal to `cve_list.len()`.
    pub cve_count: u32,
    /// CVE identifiers referenced by the advisory (empty when none).
    pub cve_list: Vec<String>,
    /// Number of packages affected by the advisory (0 when unknown).
    pub affected_package_count: u32,
    /// Count of findings per severity level (empty when severity metadata is absent).
    pub severity_breakdown: HashMap<String, u32>,
}
```

- `Default` is derived so that "all-None input" maps to `VulnerabilitySummary::default()`. The tests compare against that value.
- Copy the derive set from `AdvisorySummary` (for example, add `utoipa::ToSchema` if siblings use it).

### File 2 (MODIFY): `modules/fundamental/src/advisory/service/advisory.rs`

Add a method on `AdvisoryService`:

```rust
use crate::advisory::model::vulnerability_summary::VulnerabilitySummary;
use trustify_module_ingestor::service::AdvisoryIngestResult; // actual crate path confirmed in Step 4

impl AdvisoryService {
    /// Builds a [`VulnerabilitySummary`] from an ingestor result for digest emails.
    ///
    /// Every `Option` field on `AdvisoryIngestResult` is guarded. `None` becomes an
    /// empty list, a zero count or an empty map. The method never panics. It returns
    /// `Result` to match the service-method convention, even though it never fails today.
    pub fn extract_vulnerability_summary(
        &self,
        result: &AdvisoryIngestResult,
    ) -> Result<VulnerabilitySummary, AppError> {
        // cves: Option<Vec<String>> -> Vec<String> (None => empty)
        let cve_list: Vec<String> = result.cves.clone().unwrap_or_default();

        // derive the count from the list itself so it always matches cve_list.len()
        let cve_count = saturating_u32(cve_list.len());

        // affected_packages: Option<Vec<AffectedPackage>> -> count only (None => 0)
        let affected_package_count =
            saturating_u32(result.affected_packages.as_ref().map_or(0, Vec::len));

        // severity_counts: Option<HashMap<String, u32>> -> HashMap (None => empty)
        let severity_breakdown = result.severity_counts.clone().unwrap_or_default();

        Ok(VulnerabilitySummary {
            cve_count,
            cve_list,
            affected_package_count,
            severity_breakdown,
        })
    }
}

/// Converts a collection length to `u32`, capping at `u32::MAX` instead of truncating.
fn saturating_u32(len: usize) -> u32 {
    u32::try_from(len).unwrap_or(u32::MAX)
}
```

Design decisions:
- **Borrowed input.** The method takes `&AdvisoryIngestResult` so callers keep ownership. Only the data that ends up in the output is cloned. `affected_packages` is borrowed with `.as_ref()` and only its length is read, so nothing is cloned for it.
- **Count derived from the list.** `cve_count` is computed from the final `cve_list`, never from the source separately. This makes acceptance criterion 4 (`cve_count == cve_list.len()`) true by construction.
- **No `unwrap()`, `expect()`, indexing, or `as u32` casts on external data.** See `null-guards.md`.
- **No extra transformation.** The task does not ask for CVE de-duplication or severity-key normalisation, so neither is added. Values pass through as-is.
- **Reuse.** If Step 4 finds an existing length-to-`u32` helper in `common`, use it instead of the local `saturating_u32`, and record the choice in the PR description.

### File 3 (CREATE): `tests/api/advisory_summary.rs`

See Step 7 below.

### Integration / out-of-scope edits (flagged for Step 9 check 1 — need user approval)

These edits are needed for the code to compile, but the files are not listed in the task. Per Step 6, they are scope flags and not plan expansions. I would present them to the user before committing:
1. `modules/fundamental/src/advisory/model/mod.rs` — add `pub mod vulnerability_summary;` (and a re-export if siblings re-export).
2. `modules/fundamental/Cargo.toml` — needed **only if** `fundamental` does not already depend on the `ingestor` crate. If it does not, this is a new cross-crate dependency (and could create a dependency cycle if `ingestor` depends on `fundamental`). I would stop and ask the user before adding it.
3. Test harness registration — `tests/Cargo.toml` (a `[[test]]` entry) or a `mod advisory_summary;` line in the test crate root, depending on how `tests/api/*.rs` are wired.

---

## Step 7 – Tests (`tests/api/advisory_summary.rs`)

Each test has a `///` doc comment and Given/When/Then sections. Assertions check values, not just lengths: the whole struct is compared against an expected `VulnerabilitySummary` with `assert_eq!`.

A helper `fn ingest_result(cves, packages, severity) -> AdvisoryIngestResult` builds the fixtures.

1. **`test_extract_summary_fully_populated`.** Input: `cves = Some(["CVE-2024-0001", "CVE-2024-0002"])`, two `AffectedPackage`s, and `severity_counts = Some({"critical": 1, "high": 3})`. Expected: `cve_count: 2` with the exact list, `affected_package_count: 2`, and the exact map.
2. **`test_extract_summary_all_none`.** All three fields are `None`. Expected: `VulnerabilitySummary::default()`, meaning a count of 0, an empty vec and an empty map. The call must not panic.
3. **`test_extract_summary_mixed_fields_default_independently`.** Each `None` field must default independently. This is the same algorithm with different data, so it uses `rstest` `#[case]` parameterisation, but only if Step 4 shows `rstest` is already used in the repo. Otherwise it becomes three separate tests. Cases:
   - `cves = Some`, the others `None`
   - `affected_packages = Some`, the others `None`
   - `severity_counts = Some`, the others `None`
4. **`test_cve_count_matches_cve_list_len`.** Covers `Some(vec![])`, one CVE and several CVEs. Asserts `summary.cve_count as usize == summary.cve_list.len()` **and** that `cve_list` equals the input values.

An extra edge case: `Some(vec![])` for `cves`, `affected_packages` and `severity_counts` gives the same result as `None` (a zeroed summary).

If the extractor is pure (it needs no DB), the tests still go in `tests/api/` as the task requires. They build `AdvisoryService` the same way the siblings in `tests/api/advisory.rs` do.

## Step 8 – Acceptance criteria mapping

| AC | Satisfied by |
|---|---|
| Valid summary from fully-populated input | Test 1 |
| None values handled without panic | Tests 2 and 3; guards use no `unwrap`/`expect`/indexing |
| Output fields always populated with defaults | Struct has no `Option` fields; tests 2 and 3 |
| `cve_count == cve_list.len()` | Count derived from the list; test 4 |

## Step 9 – Self-verification (planned)

- **1 Scope containment:** FLAGGED. The `model/mod.rs`, possible `Cargo.toml` and test registration edits are listed for user approval.
- **2 Untracked files:** check `model/` and `tests/api/` for stray files.
- **3 Sensitive patterns:** scan the diff for secrets. None are expected.
- **5 Duplication:** confirm no existing summary or length-conversion helper is duplicated.
- **6 Documentation currency:** no public API, endpoint or config change, so this is expected to PASS.
- **10 Cross-section references:** confirm the listed paths match the created files.
- **11 Data-flow trace:** trace `IngestorService::ingest_advisory()` → `AdvisoryIngestResult` → `extract_vulnerability_summary` → `VulnerabilitySummary`.
- **13 Contract & sibling parity:** the method signature matches the `Result<T, AppError>` siblings, and the struct derives match `AdvisorySummary`.
- **14 CI checks:** run the commands recorded from `CONVENTIONS.md`. Fallback: `cargo fmt --check`, `cargo clippy -- -D warnings`.
- **15 Module tests (Rust):** resolve the modified crates via `cargo metadata` (`trustify-module-fundamental` and the tests crate), then run `cargo test -p <crate>` for each.

## Step 10 – Commit / PR (simulated)

```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(advisory): add vulnerability summary extractor for digest emails

Adds AdvisoryService::extract_vulnerability_summary(), which turns an
AdvisoryIngestResult into a VulnerabilitySummary with non-optional
fields, defaulting each None aggregate independently.

Implements TC-9211"
```

The PR has base `main` (fork detection runs first). The PR body starts with `Implements [TC-9211](<webUrl>)`.

## Step 11 – Jira (simulated)

- Set `customfield_10875` to the PR URL as an ADF `inlineCard`.
- Add a comment with the PR link, a summary of changes and deviations (the scope-flagged registration files), ending with the implement-task footnote.
- Transition the issue to **In Review**.
