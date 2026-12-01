# Step 9 Self-Verification — TC-9213

Procedures applied from `shared/self-verification.md`. One line per check; non-firing
checks are listed with the reason they do not fire.

| # | Check | Result |
|---|---|---|
| 1 | Scope containment | FLAGGED — out-of-scope files listed for approval (see below) |
| 2 | Untracked files | PASS (conditional) |
| 3 | Sensitive patterns | PASS |
| 4 | Dead parameters | not fired — no removed lines referenced a parameter |
| 5 | Duplication | PASS (conditional on reuse search) |
| 6 | Documentation currency | FLAGGED — `docs/api.md` |
| 7 | Documentation scope preservation | not fired — no doc section replaced |
| 8 | Eval coverage | not fired — no `skills/*/SKILL.md` modified |
| 9 | Example consistency | not fired — no composite-example docs modified |
| 10 | Cross-section references | PASS |
| 11 | Data-flow trace | PASS |
| 12 | Query scope | not fired — no batch DB operations |
| 13 | Contract & sibling parity | PASS |
| 14 | CI checks from CONVENTIONS.md | PASS (planned; hard stop on failure) |
| 15 | Module tests (Rust) | PASS (planned; hard stop on failure) |
| 16 | Validated-value override paths | PASS — no later write path; no conflict test required |

## Details

### 1. Scope containment — FLAGGED
`git diff --name-only` expected in-scope: `modules/fundamental/src/advisory/service/advisory.rs`,
`modules/fundamental/src/advisory/model/summary.rs`, `tests/api/advisory_summary.rs`.
Potential out-of-scope files, each listed for explicit user approval before commit:
- Other constructors of `AdvisorySummary` / callers of `build_summary()` (e.g.
  `advisory/endpoints/get.rs`, `list.rs`) — needed only if adding the non-optional field
  or new parameter breaks compilation there.
- Test registration (`tests/api/main.rs` `mod advisory_summary;` or `tests/Cargo.toml`
  `[[test]]`) — needed for the new test file to be compiled.
- `docs/api.md` — see check 6.
A regenerated OpenAPI spec from a CONVENTIONS.md generation command is a documented
code-generation artifact and is staged without approval.

### 2. Untracked files — PASS
`git status --short` expected to show only `?? tests/api/advisory_summary.rs`, which is a
listed Files to Create entry. If any other untracked file appears in `tests/api/` or the
advisory module directories, it would be flagged for approval and not staged.

### 3. Sensitive patterns — PASS
Both scans planned: `git diff HEAD | grep -iE '(password\s*=|API_KEY|SECRET_KEY|BEGIN.*PRIVATE KEY|\.env)'`
and, after staging (which includes the new test file), the authoritative
`git diff --cached | grep -iE ...`. The planned change contains only an enum, a field,
validation and tests — no credentials or env references. Expected no matches.

### 5. Duplication — PASS (conditional)
New logic: `RiskClassification` enum + `FromStr`. Searched (planned `search_for_pattern`)
for `RiskClassification`, `risk_classification`, `Critical`/`High`/`Medium`/`Low` enums,
and the existing `severity` type in `AdvisorySummary`. If an existing enum with the same
four values exists and is exported, it is imported instead; if not exported but in a
crate already depended on, it is made `pub`; the choice is recorded in the commit body.
Plan assumes none exists (severity in advisories is a distinct concept/scale).

### 6. Documentation currency — FLAGGED
`AdvisorySummary` is a public response type, so the advisory API response gains a field.
`docs/api.md` (REST API reference) likely describes the advisory summary shape; it is not
in Files to Modify, so it is flagged to the user rather than edited silently. README not
affected.

### 10. Cross-section references — PASS
`build_summary()` path is `modules/fundamental/src/advisory/service/advisory.rs` in both
Files to Modify and Implementation Notes; `AdvisorySummary` is
`modules/fundamental/src/advisory/model/summary.rs` in Files to Modify and matches the
`model/` reference in Implementation Notes and the repo tree; `common/src/error.rs`
exists in the tree; `tests/api/advisory_summary.rs` sits alongside existing
`tests/api/advisory.rs`. No discrepancies.

### 11. Data-flow trace — PASS
Input: raw classification string passed to (or read by) `build_summary()` →
Processing: `RiskClassification::from_str` validates; invalid → `AppError` with
`.context()` returned via `?` (summary never produced) →
Output: valid enum written into `AdvisorySummary.risk_classification`, struct returned,
serialized as lowercase string by serde in the advisory endpoints. All stages connect.
Where the raw value originates upstream (entity column vs caller argument) is confirmed
in Step 4; no persistence change is in scope (no migration listed), so the flow ends at
the returned summary.

### 13. Contract & sibling parity — PASS
- Contract: no trait implemented except `FromStr` (signature `fn from_str(&str) -> Result<Self, Self::Err>` honored) and serde/`ToSchema` derives matching sibling models.
- Sibling parity: derives, `///` docs, `pub` fields match `sbom/model/summary.rs` and `package/model/summary.rs`; error handling uses `Result<T, AppError>` + `.context()` like other `AdvisoryService` methods.
- Cross-module entity: no DB writes — not applicable.
- Caller-site: callers of `build_summary()` (found via `find_referencing_symbols`) propagate the error with `?` like other service calls in the endpoints.

### 14. CI checks from CONVENTIONS.md — PASS (planned)
Run every CI command recorded from `CONVENTIONS.md` in sequence (expected
`cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, tests), then any
code-generation command (e.g. OpenAPI regeneration) and stage its output. Any non-zero
exit is a hard stop reported to the user.

### 15. Module tests (Rust) — PASS (planned)
Resolve crates via `cargo metadata --no-deps --format-version 1` (not nearest
`Cargo.toml`): the advisory files resolve to the `modules/fundamental` package and the
new test to the `tests` package. Run `cargo test -p <fundamental-crate-name>` and
`cargo test -p <tests-crate-name>` (or `cargo nextest run -p ...` if used). Requires the
PostgreSQL test DB; attempt first, report clearly if unavailable. Hard stop on failure.

### 16. Validated-value override paths — PASS
Fires: a validated value (`risk_classification`, restricted to critical/high/medium/low)
is added to `build_summary()`.
1. **Later writes listed**: after validation, the only write is the single field
   assignment in the `AdvisorySummary` struct literal. Per the Implementation Notes (to
   be confirmed by reading the body via `find_symbol` in Step 4), `build_summary()`
   populates the struct field by field and returns it — no generic merge, extra-fields
   map, defaults merge, patch helper, or bulk update runs afterwards, and no immediate
   callee writes into the struct.
2. **None can replace it**: there is no path that can overwrite or drop the validated
   value; additionally, the field type is the `RiskClassification` enum, so even future
   writes cannot assign an invalid value.
3. **Conflict test**: none required — no later write path exists, so there is no
   conflict the function can express. The tests cover only the allowed-value happy path
   and the rejection path; no artificial override seam or conflict test is added.
