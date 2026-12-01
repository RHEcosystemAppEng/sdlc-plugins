# Jira API Metadata (jira.create_issue parameters)

```
jira.create_issue(
  cloudId: "mock-cloud-id-for-eval",
  projectKey: "ACME",
  issueTypeName: "Task",
  summary: "Fix swapped operands in compute_risk_score and migrate persisted assessment risk scores",
  description: <task description body below, markdown>,
  additional_fields: {
    "labels": ["ai-generated-jira"]
  }
)
```

Follow-up operations (Steps 5b and 5c):

```
jira.create_issue_link(
  link_type: "Blocks",
  inward_issue_key: <created-task-key>,   # Task blocks the Bug
  outward_issue_key: "ACME-520"
)
```

After creation, re-fetch the task with `jira.get_issue(<created-task-key>)`, compute the digest with
`python3 scripts/sha256-digest.py /tmp/desc-<task-key>.txt`, and post the standalone comment
`[sdlc-workflow] Description digest: <tagged-digest>` (no footnote).

---

## Repository
acme-backend

## Target Branch
main

## Description
Fixes ACME-520. `compute_risk_score()` in the risk engine divides total dependencies
by vulnerable dependencies instead of the other way round, so every risk assessment
gets an inflated score. For example, an SBOM with 100 dependencies of which 5 are
vulnerable scores `20.0` instead of `0.05`. The score is persisted to
`assessments.risk_score` when the assessment is created and is never recomputed on
read, so fixing the function alone only corrects future assessments. This task fixes
the calculation, adds a reproducer test, and adds a Diesel data migration that
corrects risk scores already stored in the database.

## Files to Modify
- `modules/risk/src/score.rs` — swap the division operands in `compute_risk_score` to `vulnerable_deps / total_deps` and guard `total_deps == 0` (return `0.0`)
- `modules/risk/tests/score_test.rs` — add the reproducer test and edge case tests for `total != vulnerable`, zero vulnerable, and zero total

## Files to Create
- `migration/<YYYY-MM-DD>-000004_fix_assessment_risk_score/up.sql` — data migration that corrects existing `assessments.risk_score` values computed with the swapped formula
- `migration/<YYYY-MM-DD>-000004_fix_assessment_risk_score/down.sql` — reverse migration (re-applies the reciprocal for rows that were finite and non-zero; `Infinity`/`NaN` rows mapped to `0.0` cannot be restored and should be left at `0.0`)

## API Changes
- `GET /api/v2/assessments/{id}` — MODIFY: the `risk_score` value in the response changes from `total/vulnerable` to the correct `vulnerable/total` (range `0.0`–`1.0`). The response schema is unchanged.

## Implementation Notes
Fixes ACME-520.

**Code fix (`modules/risk/src/score.rs::compute_risk_score`)**
- The current body is `total_deps as f64 / vulnerable_deps as f64`. Change it to
  `vulnerable_deps as f64 / total_deps as f64`.
- Add an explicit guard: when `total_deps == 0`, return `0.0`. Otherwise the corrected
  formula would produce `NaN`. With the corrected formula, `vulnerable_deps == 0` now
  yields `0.0` naturally (previously `+Infinity`).
- Keep the signature `pub fn compute_risk_score(total_deps: u32, vulnerable_deps: u32) -> f64`
  unchanged. Its only caller, `modules/risk/src/assessment.rs::create_assessment`,
  passes `(total_deps, vulnerable_deps)` in that order and needs no change.

**Reproducer test (`modules/risk/tests/score_test.rs`)**
- Follow the existing pattern in `test_risk_score_all_vulnerable`: a plain `#[test]`
  function that calls `compute_risk_score(...)` directly and checks with `assert_eq!`
  (use an epsilon comparison such as `(score - 0.05).abs() < f64::EPSILON` if exact
  float equality is a concern).
- Scenario from the Steps to Reproduce: 100 total dependencies, 5 vulnerable.
  - Before the fix: `compute_risk_score(100, 5)` returns `20.0` (Actual Result), so the test fails.
  - After the fix: it returns `0.05` (Expected Result), so the test passes.
- The existing test `test_risk_score_all_vulnerable` (`10, 10 → 1.0`) does not detect
  the bug because operand order does not matter when the inputs are equal. Keep it as
  a regression test.

**Persistence impact and data migration**
- Persistence boundary: `modules/risk/src/assessment.rs::create_assessment` runs
  `diesel::insert_into(assessments::table).values((..., assessments::risk_score.eq(score), ...))`.
  This writes to table `assessments`, column `risk_score` (`DOUBLE PRECISION`), once
  at ingestion time (assessment creation).
- `modules/risk/src/endpoints.rs::get_assessment` reads the stored value directly
  (`assessments::table.find(id).first::<Assessment>()`) and never recomputes it, so
  existing rows stay wrong unless they are migrated.
- Follow the existing Diesel migration convention in `migration/`:
  `YYYY-MM-DD-NNNNNN_description/` containing `up.sql` and `down.sql`. The existing
  entries are `2024-01-15-000001_create_sboms`, `2024-02-20-000002_create_assessments`
  and `2024-03-10-000003_add_severity_column`. Use the next sequence number `000004`
  and the implementation date.
- Migration logic. The stored value is `total/vulnerable` and the correct value is
  `vulnerable/total = 1 / stored`, so existing rows can be corrected without the
  original counts (which the `assessments` table does not store):
  ```sql
  -- up.sql
  UPDATE assessments
  SET risk_score = CASE
      WHEN risk_score = 'NaN'::float8      THEN 0.0   -- 0/0 under old formula
      WHEN risk_score = 'Infinity'::float8 THEN 0.0   -- total/0 under old formula (no vulnerable deps)
      WHEN risk_score <> 0                 THEN 1.0 / risk_score
      ELSE risk_score
  END;
  ```
  `down.sql` should apply `1.0 / risk_score` to finite non-zero values. Document in a
  SQL comment that rows mapped from `Infinity`/`NaN` to `0.0` cannot be restored.
- If dependency and vulnerability counts can be reliably re-derived from the linked
  SBOM (`assessments.sbom_id` → `sboms`), recomputing from source data is an
  acceptable alternative. The reciprocal approach is preferred because it is exact up
  to floating-point rounding and needs no joins.
- Deploy the migration in the **same release/PR** as the code fix. Diesel runs each
  migration only once. Any assessment created with the old code after the migration
  runs would not be corrected, and the migration must not be re-run on rows already
  produced by the fixed code.

**Conventions**
- The repository has no `CONVENTIONS.md`. Follow the existing Diesel query style in
  `assessment.rs`/`endpoints.rs` and the test style in `score_test.rs`.

## Reuse Candidates
- `modules/risk/src/score.rs::compute_risk_score` — fix in place; do not introduce a new scoring function
- `modules/risk/src/assessment.rs::create_assessment` — sole caller and persistence point; picks up the fix with no changes
- `modules/risk/tests/score_test.rs::test_risk_score_all_vulnerable` — test pattern (direct call + `assert_eq!`) to copy for the reproducer
- `migration/2024-03-10-000003_add_severity_column/` — most recent Diesel migration; use as the structural template for the new `up.sql`/`down.sql`

## Acceptance Criteria
- [ ] A reproducer test in `modules/risk/tests/score_test.rs` asserts `compute_risk_score(100, 5) == 0.05`; it fails before the fix (returns `20.0`) and passes after
- [ ] `compute_risk_score` computes `vulnerable_deps / total_deps`
- [ ] `compute_risk_score(n, 0)` returns `0.0` (not `Infinity`) and `compute_risk_score(0, 0)` returns `0.0` (not `NaN`)
- [ ] A Diesel data migration `migration/<YYYY-MM-DD>-000004_fix_assessment_risk_score/` (with `up.sql` and `down.sql`) corrects existing `assessments.risk_score` records that were persisted with the wrong formula (reciprocal for finite non-zero values; `Infinity`/`NaN` mapped to `0.0`)
- [ ] After the migration, `GET /api/v2/assessments/{id}` returns the corrected `risk_score` for assessments created before the fix
- [ ] New assessments created through `create_assessment` persist the correct score
- [ ] No regressions: all existing tests pass, including `test_risk_score_all_vulnerable`

## Test Requirements
- [ ] Reproducer test: call `compute_risk_score(100, 5)` and assert the result equals `0.05` (vulnerable/total). Before the fix the function returns `20.0` (total/vulnerable), so the test must fail on the current code and pass after the fix
- [ ] Edge case test: `compute_risk_score(100, 0)` returns `0.0` (previously `+Infinity`)
- [ ] Edge case test: `compute_risk_score(0, 0)` returns `0.0` (previously `NaN`)
- [ ] Asymmetric case test, e.g. `compute_risk_score(4, 1) == 0.25`, to guard against operand-order regressions
- [ ] Migration test (or manual verification against a test DB): seed `assessments` rows with `risk_score` values `20.0`, `'Infinity'` and `'NaN'`, run the migration, and assert they become `0.05`, `0.0` and `0.0`
- [ ] Existing `test_risk_score_all_vulnerable` still passes

## Verification Commands
- `cargo test -p risk score` — all score tests pass, including the new reproducer
- `diesel migration run` then `diesel migration redo` — migration applies and reverts cleanly
- `curl -s http://localhost:8080/api/v2/assessments/{id} | jq .risk_score` — for an SBOM with 100 deps / 5 vulnerable, returns `0.05`

## Bug Context

- **Bug**: [ACME-520](https://mock-jira.example.com/browse/ACME-520)
- **Steps to Reproduce**: Ingest an SBOM with 100 total dependencies (5 vulnerable), create a risk assessment for it, retrieve it via `GET /api/v2/assessments/{id}`, inspect `risk_score`.
- **Expected Result**: `risk_score` is `5 / 100 = 0.05` (vulnerable / total).
- **Actual Result**: `risk_score` is `100 / 5 = 20.0` (total / vulnerable); numerator and denominator are swapped.
- **Root Cause**: `modules/risk/src/score.rs::compute_risk_score` computes `total_deps / vulnerable_deps` instead of `vulnerable_deps / total_deps`. The wrong value is persisted to `assessments.risk_score` once at creation by `create_assessment` and served as-is by `get_assessment`, so existing rows need a data migration in addition to the code fix.
