# Implementation Plan — TC-9212

**Summary**: Add validated data classification to the SBOM ingest payload builder
**Repository**: trustify-backend (Serena instance `serena_backend`)
**Target Branch**: main
**Mode**: default (no Target PR, no Bookend Type) — branch `TC-9212` from `main`, PR → `main`

## Step 0 – Project Configuration

The mock CLAUDE.md has a Repository Registry (trustify-backend / serena_backend / `./`),
a Jira Configuration (Project key TC, Cloud ID, Feature issue type ID 10142) and a Code
Intelligence section that uses the `mcp__<serena-instance>__<tool>` convention. Validation passes.

## Step 1 – Parsed task

| Section | Value |
|---|---|
| Repository | trustify-backend |
| Target Branch | main |
| Files to Modify | `modules/fundamental/src/sbom/service/sbom.rs`, `modules/fundamental/src/sbom/model/details.rs` |
| Files to Create | `tests/api/sbom_ingest_payload.rs` |
| API Changes | none |
| Dependencies | none |
| Target PR / Bookend Type | absent → **default** mode |
| GitHub Issue (customfield_10747) | not set in the mock → `Closes` line skipped |

All required sections are present.

## Steps 1.5–3 (simulated, not executed)

- 1.5: fetch comments, find the `[sdlc-workflow] Description digest:` comment, compare digests (not run in this eval).
- 2: no dependencies.
- 3: assign to the current user and transition to In Progress (not run in this eval).

## Step 4 – Understanding the code (planned Serena calls)

- `mcp__serena_backend__get_symbols_overview` on `sbom/service/sbom.rs` and `sbom/model/details.rs`.
- `mcp__serena_backend__find_symbol("SbomService/build_ingest_payload", include_body=true)`
  to confirm the current order: write the standardized fields into the map, **then merge `extra_fields` last**.
- `mcp__serena_backend__find_referencing_symbols` on `build_ingest_payload` and on
  `SbomDetails`. This lists every caller, so I can confirm none already sends a
  `data_classification` key through `extra_fields` (that would change behaviour under the
  new conflict rejection) and find every `SbomDetails { .. }` struct literal that the new field would break.
- `find_symbol("AppError")` in `common/src/error.rs` to reuse the existing error variant
  (e.g. `AppError::BadRequest` / validation variant) and the `.context()` pattern.
- `search_for_pattern("public|internal|restricted")` and `search_for_pattern("Classification")`
  to check whether a classification enum or allowed-set constant already exists (Reuse rule).
- Read `CONVENTIONS.md` at the repo root and record its CI check commands (expected:
  `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, tests) for Step 9 check 14.
- Siblings for convention analysis: `sbom/model/summary.rs`, `advisory/model/details.rs`
  (severity field = validated-value precedent), `advisory/service/advisory.rs`; tests: `tests/api/sbom.rs`, `tests/api/advisory.rs`.

Discovered conventions (binding for Steps 6–7):
- Errors: `Result<T, AppError>` with `.context(...)`.
- Models: `#[derive(Clone, Debug, Serialize, Deserialize, ToSchema)]` structs under `model/`, with snake_case fields.
- Tests: integration tests in `tests/api/`, real PostgreSQL test DB, `assert_eq!` style.
- Docs: README.md, docs/api.md, docs/architecture.md. No API change, so I don't expect any doc updates.

## Step 5 – Branch

```
git checkout main && git pull && git checkout -b TC-9212
```

## Step 6 – Changes

### 1. `modules/fundamental/src/sbom/model/details.rs` (modify)

Add a validated classification type and the field on `SbomDetails`:

```rust
/// Data sensitivity classification for an SBOM. Only these three values are valid.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, ToSchema)]
#[serde(rename_all = "lowercase")]
pub enum DataClassification {
    Public,
    Internal,
    Restricted,
}

impl DataClassification {
    /// Payload key under which the classification is written.
    pub const PAYLOAD_KEY: &'static str = "data_classification";

    /// Returns the canonical lowercase wire value.
    pub fn as_str(&self) -> &'static str { match self { Self::Public => "public", Self::Internal => "internal", Self::Restricted => "restricted" } }
}

impl std::str::FromStr for DataClassification {
    type Err = AppError;
    /// Parses a classification and rejects anything outside public/internal/restricted.
    fn from_str(s: &str) -> Result<Self, Self::Err> { /* match exact values, else Err(AppError::BadRequest(..)) */ }
}

pub struct SbomDetails {
    // ...existing fields...
    /// Data sensitivity classification of the SBOM (public, internal or restricted).
    pub data_classification: Option<DataClassification>,
}
```

- The field is `Option` so existing `SbomDetails` producers keep compiling and records
  without a classification serialize as `null`. If `find_referencing_symbols` shows
  exhaustive struct literals, I would add `data_classification: None` to them. Those edits
  are outside the listed scope, so they get raised as Step 9 scope flags.
- Reuse: if the Step 4 search finds an existing classification enum or constant, I import it instead of defining this one.
- Placing the enum in `details.rs` keeps it inside the listed scope. It is the only type the model needs.

### 2. `modules/fundamental/src/sbom/service/sbom.rs` (modify)

Change `build_ingest_payload()`. The `extra_fields` parameter name and type stay the same, as the Implementation Notes require:

1. Accept the classification input (new `data_classification: &str` argument, or a field
   on the existing input struct if `build_ingest_payload` already takes one; I follow
   whichever shape the existing signature uses). Parse it with
   `DataClassification::from_str(..).context("invalid data_classification for SBOM ingest payload")?`
   **before** the map is built, so an invalid value never produces a payload.
2. Write `DataClassification::PAYLOAD_KEY → classification.as_str()` alongside the other standardized fields.
3. **Override-path protection (the key design point).** `extra_fields` is merged into the
   same map *after* the standardized fields. A caller-supplied
   `extra_fields["data_classification"] = "top-secret"` would silently replace the validated
   value, which breaks AC2 ("a payload built with a valid classification always carries that
   value") and gets around AC1. Before the merge, reject a conflicting key fail-fast:

   ```rust
   if extra_fields.contains_key(DataClassification::PAYLOAD_KEY) {
       return Err(AppError::BadRequest(format!(
           "extra_fields must not set reserved key '{}'", DataClassification::PAYLOAD_KEY
       )))
       .context("conflicting data_classification in extra_fields");
   }
   ```

   I chose rejection over "re-apply the validated value after the merge" for three reasons:
   it fails closed, it surfaces caller bugs instead of hiding them, and it doesn't depend on
   the merge order staying the same in future edits. The merge of every other key in
   `extra_fields` is unchanged.
4. Update the function's doc comment: the classification is validated, and `extra_fields`
   may not contain the reserved `data_classification` key.

Callers: if the signature gains a parameter, every caller from `find_referencing_symbols`
needs updating. Those callers are outside Files to Modify, so they are listed for user
approval in Step 9 check 1 rather than edited silently.

### 3. `tests/api/sbom_ingest_payload.rs` (create)

Follows the `tests/api/sbom.rs` setup and `assert_eq!` style. Every test has a `///` doc comment, and the non-trivial ones have Given/When/Then comments.

- `build_ingest_payload_accepts_allowed_classification`, parameterized with `rstest`
  `#[case("public")] #[case("internal")] #[case("restricted")]`. It asserts the call returns
  `Ok` and that `payload["data_classification"] == json!(case)`, which is a value-based
  check. If `tests/Cargo.toml` doesn't already depend on `rstest`, I would use a table-driven
  loop instead and not add the dependency.
- `build_ingest_payload_rejects_disallowed_classification`, parameterized over
  `"secret"`, `""`, `"PUBLIC"` (case-sensitive) and `"public "`. It asserts `Err`, matches the
  `AppError` variant, and checks that no payload is returned.
- `build_ingest_payload_rejects_extra_fields_overriding_classification` is the conflict test
  required by check 16. Given a valid classification `"restricted"` and
  `extra_fields = {"data_classification": "public"}`, it asserts the builder returns `Err`
  (the generic merge cannot replace the validated value).
- `build_ingest_payload_preserves_other_extra_fields` is a regression test. Given a valid
  classification and `extra_fields = {"source": "scanner-x"}`, it asserts the payload carries
  both `data_classification == "restricted"` and `source == "scanner-x"`, so the merge
  still works for keys that don't conflict.

Test registration: if `tests/Cargo.toml` declares each test target explicitly (`[[test]]`)
or there is a `tests/api/mod.rs`, registering the new file needs an edit outside the listed
scope. That edit is flagged in Step 9 check 1 for approval.

## Step 7 – Test run

`cargo test -p <crate>` for each crate resolved through `cargo metadata` (the fundamental
module crate and the tests crate). See self-review check 15.

## Step 8 – Acceptance Criteria

| AC | How it is satisfied |
|---|---|
| `build_ingest_payload()` rejects a `data_classification` outside the allowed set | `DataClassification::from_str` runs before the payload is built and returns `AppError` with `.context()`. Covered by the reject test. |
| A payload built with a valid classification always carries that value | The value is written as a standardized field, and `extra_fields` cannot replace it because a conflicting key is rejected. Covered by the accept test and the override-conflict test. |

## Step 10 – Commit

```
git commit --trailer="Assisted-by: Claude Code (Claude Opus 5.5)" -m "feat(sbom): add validated data_classification to ingest payload

Add a DataClassification enum (public, internal, restricted) and a
data_classification field on SbomDetails. build_ingest_payload() now
validates the classification before building the payload and returns
AppError with context on an invalid value.

Because extra_fields is merged into the payload after the standardized
fields, a caller-supplied data_classification key could silently
replace the validated value. The builder now rejects extra_fields that
contain the reserved data_classification key (fail-closed) instead of
relying on merge order. Other extra_fields keys merge unchanged.

Add integration tests for allowed values, rejected values, the
extra_fields override conflict, and preservation of non-conflicting
extra fields.

Implements TC-9212"
```

PR: `gh pr create --base main` (or the fork form if an `upstream` remote exists). Title
`feat(sbom): add validated data_classification to ingest payload`. The body contains
`Implements [TC-9212](https://redhat.atlassian.net/browse/TC-9212)`, a summary of the
override-path protection, and the scope approvals if any were needed. There is no `Closes`
line because no GitHub issue is linked.

## Step 11 – Jira (simulated)

Set `customfield_10875` to the PR URL (ADF inlineCard). Post a comment with the PR link,
the change summary, and the deviation note: conflicting `extra_fields` keys are now
rejected. The comment ends with the implement-task footnote. Transition the issue to In Review.
