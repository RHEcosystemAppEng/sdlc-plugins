# Step 9 Self-Verification — TC-9212

Applied against the planned change in plan.md, using the procedures in
`shared/self-verification.md`. This is a simulated run. Commands that would execute are shown, and nothing was actually run.

| # | Check | Fires? | Result |
|---|---|---|---|
| 1 | Scope containment | always | PASS, conditional (see below) |
| 2 | Untracked files | yes (new test file in `tests/api/`) | PASS |
| 3 | Sensitive patterns | always | PASS |
| 4 | Dead parameters | no lines referencing a parameter were removed | not fired |
| 5 | Duplication | yes (new enum and validation logic) | PASS, conditional |
| 6 | Documentation currency | borderline: the public service signature and model changed, no REST API change | PASS |
| 7 | Documentation scope preservation | no doc section replaced | not fired |
| 8 | Eval coverage | no `skills/*/SKILL.md` modified | not fired |
| 9 | Example consistency | no docs with composite examples modified | not fired |
| 10 | Cross-section references | yes (task lists file paths) | PASS |
| 11 | Data-flow trace | yes (new feature) | PASS |
| 12 | Query scope | no batch DB operations | not fired |
| 13 | Contract & sibling parity | yes (siblings and shared AppError) | PASS |
| 14 | CI checks from CONVENTIONS.md | always | PASS (planned) |
| 15 | Module tests (Rust) | yes | PASS (planned) |
| 16 | Validated-value override paths | **yes: a validated value was added** | FLAGGED, then resolved |

## Details

### 1. Scope containment
`git diff --name-only` is expected to show:
- `modules/fundamental/src/sbom/service/sbom.rs`: in Files to Modify
- `modules/fundamental/src/sbom/model/details.rs`: in Files to Modify
- `tests/api/sbom_ingest_payload.rs`: in Files to Create

Possible out-of-scope edits. If any is needed it gets listed for explicit user approval before commit, and it is not edited silently:
- callers of `build_ingest_payload()`, if the signature gains a classification argument
- `SbomDetails { .. }` struct literals elsewhere that need `data_classification: None`
- `tests/Cargo.toml` or `tests/api/mod.rs`, if test targets are registered explicitly

If none of these come up, the result is PASS.

### 2. Untracked files
`git status --short` shows `?? tests/api/sbom_ingest_payload.rs`. It is a listed Files to
Create entry and will be staged. No other untracked files are near the modified files. PASS.

### 3. Sensitive patterns
`git diff HEAD | grep -iE '(password\s*=|API_KEY|SECRET_KEY|BEGIN.*PRIVATE KEY|\.env)'`, plus
the same scan on `git diff --cached` after staging, which also covers the new test file. The
change contains only classification strings (`public`, `internal`, `restricted`, and the test
value `"secret"`). None of them match the pattern. PASS.

### 5. Duplication
I would search with `search_for_pattern` for `Classification`, `"restricted"`, and
`allowed_.*values`. I would also look at the `advisory/model/summary.rs` severity field as a
precedent for a validated enum. If an existing classification type or parse helper turns up,
I reuse it under the Step 6 Reuse rules and remove the new enum. As planned, there is no
overlap. PASS.

### 6. Documentation currency
There is no REST endpoint change (API Changes: none), and `docs/api.md` describes HTTP
endpoints, not the internal payload builder. The rustdoc on `build_ingest_payload` is
updated to document validation and the reserved key. No external doc describes the
modified behaviour. PASS.

### 10. Cross-section references
`build_ingest_payload()` is placed in `modules/fundamental/src/sbom/service/sbom.rs` in both
Files to Modify and Implementation Notes. `AppError` is placed in `common/src/error.rs`,
which matches the repo structure. The model path `modules/fundamental/src/sbom/model/` matches
`details.rs`. The paths agree. PASS.

### 11. Data-flow trace
- **Input**: the caller supplies the classification string and `extra_fields`.
- **Processing**: `DataClassification::from_str` validates first and fails with `AppError` plus context. The reserved key check on `extra_fields` runs next and also fails with `AppError` plus context.
- **Output**: the payload map contains `data_classification` as a standardized field, and the non-conflicting `extra_fields` keys are merged in after it.

Each stage connects to the next. Ingestor-side persistence of the field is not in the task
scope (no entity or migration listed), and `SbomDetails` gains the field so it can be read
back. Whether to persist it into the `sbom` entity will be noted to the user as possibly
out of scope. The trace is complete for the stated scope. PASS.

### 13. Contract & sibling parity
- **Contract**: `FromStr for DataClassification` uses `Err = AppError`, and the service function keeps `Result<_, AppError>`. PASS.
- **Sibling parity**: the new enum follows the derive set used by sibling model structs (`Serialize`, `Deserialize`, `ToSchema`) and the advisory severity pattern. Errors use `.context()` as in the other service methods. PASS.
- **Cross-module entity**: no DB write is introduced. Not applicable, PASS.
- **Caller-site**: existing callers pass `extra_fields` through unchanged, and the parameter is not renamed. `find_referencing_symbols` confirms whether any caller currently puts `data_classification` in `extra_fields`. If one does, it would now error, so it would be raised with the user. PASS, conditional.

### 14. CI checks from CONVENTIONS.md
I would run, in sequence, the commands recorded from `CONVENTIONS.md` (expected:
`cargo fmt --all -- --check`, `cargo clippy --all-targets --all-features -- -D warnings`,
`cargo test`). There is no code generation step because there is no OpenAPI change. Any
non-zero exit is a hard stop and gets reported to the user.

### 15. Module tests (Rust)
`cargo metadata --no-deps --format-version 1` resolves the owning packages: the
`modules/fundamental` crate (for example `trustify-module-fundamental`) for `sbom.rs` and
`details.rs`, and the `tests` crate for the new test file. Then I run `cargo test -p <fundamental-crate>`
and `cargo test -p <tests-crate>` against the PostgreSQL test DB. A failure is a hard stop.

### 16. Validated-value override paths: FLAGGED, then resolved
1. **Later writes after the validated assignment**: in `build_ingest_payload()`, the
   standardized fields, now including `data_classification`, are written to the map, and then
   **`extra_fields` is merged into the same map last**. That generic merge is a later write path.
2. **Can it replace the value?** Yes. `extra_fields = {"data_classification": "anything"}`
   would overwrite the validated value after validation, which defeats AC1 and AC2.
   **Resolution**: before the merge, reject any `extra_fields` entry whose key is
   `data_classification`, and return `AppError` with `.context()` (fail-fast, following the
   project's error handling). The fix doesn't depend on call order. Re-applying the value
   after the merge was considered and rejected, because it silently hides caller bugs.
3. **Conflict test**: `build_ingest_payload_rejects_extra_fields_overriding_classification`
   proves that a generic override cannot change the validated value.
   `build_ingest_payload_preserves_other_extra_fields` confirms the fix doesn't break the
   merge for keys that don't conflict.

The flag is resolved before Step 10.
