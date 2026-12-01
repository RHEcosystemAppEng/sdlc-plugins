# Implementation Plan — TC-9213

**Summary**: Add validated risk classification to the advisory summary builder
**Repository**: trustify-backend (Serena instance: `serena_backend`)
**Mode**: default (Target Branch `main`, no Target PR, no Bookend Type)

## Step 0 – Project Configuration validation

`claude-md-mock.md` contains Repository Registry (trustify-backend / serena_backend / `./`),
Jira Configuration (Project key TC, Cloud ID, Feature issue type ID 10142) and Code
Intelligence (`mcp__<serena-instance>__<tool>`). Validation passes.

## Step 1 – Parsed task

| Section | Value |
|---|---|
| Repository | trustify-backend |
| Target Branch | main |
| Files to Modify | `modules/fundamental/src/advisory/service/advisory.rs`, `modules/fundamental/src/advisory/model/summary.rs` |
| Files to Create | `tests/api/advisory_summary.rs` |
| API Changes | none |
| Dependencies | none |
| Target PR / Bookend Type | absent → **default** mode |
| GitHub Issue (customfield_10747) | would be read from the issue; empty in mock → no `Closes` line |

All required sections are present.

## Steps 1.5 – 3 (simulated, no external calls)

- 1.5: would fetch comments and compare the `[sdlc-workflow] Description digest:` digest; not executed in eval.
- 2: no dependencies to verify.
- 3: would assign to current user and transition TC-9213 → In Progress.

## Step 4 – Understand the code (planned Serena usage)

- `mcp__serena_backend__get_symbols_overview` on `advisory/service/advisory.rs` and `advisory/model/summary.rs`.
- `mcp__serena_backend__find_symbol("AdvisoryService/build_summary", include_body=true)` and `find_symbol("AdvisorySummary", include_body=true)`.
- `mcp__serena_backend__find_referencing_symbols` on `AdvisorySummary` and `build_summary` to find every struct literal / caller that must keep compiling (likely `advisory/endpoints/list.rs`, `advisory/endpoints/get.rs`).
- Read `common/src/error.rs` for the `AppError` variant used for invalid input (e.g. `AppError::BadRequest`) and the `.context()` pattern.
- Read `CONVENTIONS.md` at repo root; extract CI check commands (expected: `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`) and any code-generation commands (e.g. OpenAPI spec generation — relevant because `AdvisorySummary` is a response type).
- Reuse search: `search_for_pattern` for `RiskClassification`, `risk_classification`, `RISK_LEVELS`, and the existing `severity` handling in `AdvisorySummary` — if a severity/risk enum with the same four values already exists (e.g. in `common` or the package/sbom model), reuse it instead of declaring a new one.
- Sibling conventions (from `sbom/model/summary.rs`, `package/model/summary.rs`, `tests/api/advisory.rs`):
  - Model structs: `#[derive(Clone, Debug, Serialize, Deserialize, ToSchema)]`, `pub` fields, `///` docs.
  - Errors: `Result<T, AppError>` with `.context()`.
  - Naming: `verb_noun` functions, `snake_case` fields, enums `PascalCase` with `#[serde(rename_all = "lowercase")]`.
  - Tests: integration tests against PostgreSQL test DB, `assert_eq!` value-based assertions.
- Docs to track: `README.md`, `docs/api.md` (REST API reference — describes advisory response shapes).

## Step 5 – Branch

```
git checkout main
git pull
git checkout -b TC-9213
```

## Step 6 – Changes

### `modules/fundamental/src/advisory/model/summary.rs` (modify)

Add a typed classification and the new field:

```rust
/// Risk classification of an advisory; only these four values are valid.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, ToSchema)]
#[serde(rename_all = "lowercase")]
pub enum RiskClassification {
    Critical,
    High,
    Medium,
    Low,
}

impl FromStr for RiskClassification {
    type Err = anyhow::Error;
    /// Parses a classification, rejecting anything outside critical/high/medium/low.
    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s {
            "critical" => Ok(Self::Critical),
            "high" => Ok(Self::High),
            "medium" => Ok(Self::Medium),
            "low" => Ok(Self::Low),
            other => Err(anyhow!("invalid risk classification: {other}")),
        }
    }
}

pub struct AdvisorySummary {
    // ...existing fields (id, title, severity, ...)
    /// Validated risk classification of the advisory.
    pub risk_classification: RiskClassification,
}
```

Using an enum (rather than a `String`) means a summary can never carry an invalid value
after construction — the type system enforces the allowed set at every later point.
(If the Step 4 reuse search finds an existing enum with exactly these values, import it
instead and record that choice in the commit body.)

### `modules/fundamental/src/advisory/service/advisory.rs` (modify)

In `AdvisoryService::build_summary()`:

1. Accept the raw classification input (`risk_classification: &str`) — or read it from
   the advisory source record if that is where it originates (confirmed in Step 4).
2. Validate first, before populating the struct:
   ```rust
   let risk_classification = RiskClassification::from_str(risk_classification)
       .map_err(|e| AppError::BadRequest(e.to_string()))
       .context("validating advisory risk_classification")?;
   ```
   (exact `AppError` variant and `.context()` form matched to `common/src/error.rs`).
3. Populate `risk_classification` in the `AdvisorySummary` literal alongside the other
   fields and return it. Per Implementation Notes, nothing writes to the struct after it
   is populated, so the validated value is the final value.
4. Update the `///` doc on `build_summary()` to state that it returns an error for a
   classification outside critical/high/medium/low.

### `tests/api/advisory_summary.rs` (create)

Using the sibling `tests/api/advisory.rs` setup (test DB context, `AdvisoryService`):

```rust
/// Verifies that each allowed classification is accepted and lands in the summary unchanged.
#[rstest]   // only if siblings already use rstest; otherwise a table-driven loop
#[case("critical", RiskClassification::Critical)]
#[case("high", RiskClassification::High)]
#[case("medium", RiskClassification::Medium)]
#[case("low", RiskClassification::Low)]
#[test_context(TrustifyContext)]
#[tokio::test]
async fn build_summary_accepts_allowed_classification(ctx, #[case] input: &str, #[case] expected: RiskClassification) -> anyhow::Result<()> {
    // Given an ingested advisory
    // When building its summary with an allowed classification
    // Then the summary carries exactly that classification
    assert_eq!(summary.risk_classification, expected);
}

/// Verifies that a classification outside the allowed set is rejected with an error.
async fn build_summary_rejects_disallowed_classification(...) {
    // Given an ingested advisory
    // When building its summary with "severe" (also cover "" and "CRITICAL" casing)
    // Then build_summary returns Err and no summary is produced
    assert!(matches!(result, Err(AppError::BadRequest(_))));
}
```

Parameterization: the four accepted cases share setup/action/assertion → parameterized
(Meszaros). If siblings do not use `rstest`, use a table-driven loop over the four
`(input, expected)` pairs instead of introducing a new dependency. The rejection test
differs in assertion shape, so it is a separate function.

No override/conflict test is added — see self-review check 16: `build_summary()` has no
later merge/bulk-update path that could replace the validated value, so there is no
conflict the function can express and no test seam is introduced for one.

### Out-of-scope edits expected (Step 9 check 1 — require user approval, not done silently)

- Callers/struct literals of `AdvisorySummary` / `build_summary()` (e.g.
  `advisory/endpoints/list.rs`, `get.rs`, any other constructor) — must be updated to
  compile once the new non-optional field / parameter is added.
- Test-target registration for `tests/api/advisory_summary.rs` (e.g. `tests/api/main.rs`
  `mod advisory_summary;` or a `[[test]]` entry in `tests/Cargo.toml`), depending on how
  siblings are wired.
- `docs/api.md` if it documents the advisory summary response shape (new
  `risk_classification` field).
- Regenerated OpenAPI spec, if CONVENTIONS.md lists a generation command — staged
  without approval as a documented code-generation artifact.

## Step 7/8 – Tests and acceptance criteria

- AC1 "rejects a classification outside the allowed set" — `FromStr` match + `?` in
  `build_summary()`; covered by `build_summary_rejects_disallowed_classification`.
- AC2 "a summary built with a valid classification always carries that value" — the
  validated enum is written once into the struct and nothing later overwrites it; the
  enum type forbids invalid values; covered by the parameterized acceptance test.

## Step 9 – Self-verification

See `self-review.md`.

## Step 10 – Commit

```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(advisory): add validated risk classification to advisory summary

Add a RiskClassification enum (critical, high, medium, low) and a
risk_classification field to AdvisorySummary. AdvisoryService::build_summary()
parses and validates the input before populating the summary and returns an
AppError with context for any value outside the allowed set.

Add integration tests covering each allowed classification and rejection of
a disallowed value.

Implements TC-9213"
```

PR: `gh pr create --base main` (fork detection via `git remote get-url upstream`
first), body starting with `Implements [TC-9213](https://redhat.atlassian.net/browse/TC-9213)`;
no `Closes` line unless customfield_10747 holds a GitHub issue URL.

## Step 11 – Jira

Set `customfield_10875` to the PR URL (ADF inlineCard), add a comment with the PR link,
summary of changes and any approved out-of-scope edits (ending with the
`implement-task` comment footnote), transition TC-9213 → In Review.
