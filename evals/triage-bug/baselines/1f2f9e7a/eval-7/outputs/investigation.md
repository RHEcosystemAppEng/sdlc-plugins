# Steps 2-3 — Reproduction/Trace and Codebase Investigation (ACME-520)

## Step 2 — Reproduce / Trace

### Runnable reproduction

The Steps to Reproduce require a running acme-backend service with a database
(ingest an SBOM, create an assessment, call `GET /api/v2/assessments/{id}`). No such
environment is available in this session, so the bug was not run directly.
Outcome: **environment-dependent**. I used code-path tracing instead.

### Code-path trace

Entry point: `GET /api/v2/assessments/{id}` (Step 3 of the reproduction).

1. `modules/risk/src/endpoints.rs::get_assessment` — loads the `Assessment` row with
   `assessments::table.find(id).first::<Assessment>(...)` and returns it as JSON.
   It **does not compute** anything; `risk_score` is whatever is stored in the DB.
2. The stored value comes from `modules/risk/src/assessment.rs::create_assessment`
   (Step 2 of the reproduction), which calls
   `compute_risk_score(total_deps, vulnerable_deps)` and inserts the result into
   `assessments.risk_score`.
3. `modules/risk/src/score.rs::compute_risk_score` returns
   `total_deps as f64 / vulnerable_deps as f64`.

Where the code goes wrong: in `compute_risk_score`. With `total_deps = 100` and
`vulnerable_deps = 5` it returns `100 / 5 = 20.0` instead of `5 / 100 = 0.05`, which
is exactly the reported Actual Result.

## Step 3 — Codebase Investigation

### Target repository

- Component `risk-engine` plus the referenced symbol `compute_risk_score()` points to
  **acme-backend** (Registry: Rust backend service, path `/home/dev/repos/acme-backend`).
- Code Intelligence: no Serena servers are configured, so I used the fallback
  (Read/Grep/Glob against the repository path). In this eval the repository content
  came from `repo-context-persistence-mock.md`.

### Affected files and symbols

| File | Symbol | Role |
|---|---|---|
| `modules/risk/src/score.rs` | `compute_risk_score(total_deps: u32, vulnerable_deps: u32) -> f64` | **Defect site**: division operands are swapped |
| `modules/risk/src/assessment.rs` | `create_assessment(conn, sbom_id, total_deps, vulnerable_deps)` | Caller; persists the score with `diesel::insert_into(assessments::table)` |
| `modules/risk/src/endpoints.rs` | `get_assessment(path, db)` | Read endpoint; returns the persisted `risk_score` as-is |
| `modules/risk/tests/score_test.rs` | `test_risk_score_all_vulnerable` | Existing unit test; passes even with the bug (`10/10 == 1.0` in either order) |

### Impact analysis (callers / consumers)

- `compute_risk_score` → called by `create_assessment` (the only caller found in the repository context).
- `create_assessment` → writes to the `assessments` table.
- `get_assessment` (`GET /api/v2/assessments/{id}`) → reads `assessments.risk_score`.
- Effect: every assessment ever created has an inflated score (whenever
  `vulnerable_deps < total_deps`). Any API consumer or UI that shows
  `risk_score` sees the wrong value.

### Edge cases found in the defect

- `vulnerable_deps = 0`, `total_deps > 0`: the buggy code computes `total / 0.0` =
  `+Infinity` (f64 does not panic). The correct value is `0.0`. Assessments of SBOMs
  with no vulnerabilities may therefore hold `Infinity` in the DB. PostgreSQL
  `DOUBLE PRECISION` accepts this.
- `vulnerable_deps = 0`, `total_deps = 0`: the buggy code computes `0.0 / 0.0` = `NaN`.
  The corrected code (`vulnerable / total`) would also produce `NaN` for `total = 0`,
  so the fix should guard this case explicitly (return `0.0` when `total_deps == 0`).
- `vulnerable_deps == total_deps`: the result is `1.0` either way. This is why the
  existing test does not catch the bug.

### Existing test patterns

- `modules/risk/tests/score_test.rs` uses plain `#[test]` functions that call
  `compute_risk_score(...)` directly and check with `assert_eq!`. The reproducer
  should follow this pattern in the same file.
- Coverage gap: no test uses `total != vulnerable`.

### Reusable code

- `modules/risk/src/score.rs::compute_risk_score`: fix in place; do not add a new function.
- `modules/risk/src/assessment.rs::create_assessment`: needs no change. It picks up the
  corrected value automatically.
- The Diesel migration layout in `migration/` is the pattern for the data migration (see below).

### CONVENTIONS.md

The acme-backend repository root has no `CONVENTIONS.md`. The Implementation Notes
therefore rely on patterns seen in the code (Diesel, `#[test]` + `assert_eq!`, Diesel
migration directories).

## Persistence-Impact Analysis

### Trace from buggy function to persistence boundary

```
compute_risk_score(total_deps, vulnerable_deps)          [modules/risk/src/score.rs]
  -> let score = compute_risk_score(...)                 [modules/risk/src/assessment.rs::create_assessment]
  -> diesel::insert_into(assessments::table)
       .values(( ..., assessments::risk_score.eq(score), ... ))
       .get_result(conn)                                 -- PERSISTENCE BOUNDARY FOUND
```

Query-side confirmation: `modules/risk/src/endpoints.rs::get_assessment` reads
`assessments.risk_score` directly with `assessments::table.find(id).first::<Assessment>()`
and never recomputes it.

### Recorded persistence details (carried to Step 5)

| Item | Value |
|---|---|
| Table | `assessments` |
| Column | `risk_score` (`DOUBLE PRECISION`) |
| Write operation | `modules/risk/src/assessment.rs::create_assessment` — `diesel::insert_into(assessments::table).values(... assessments::risk_score.eq(score) ...)` |
| Write timing | **Ingestion time.** Written once when the assessment is created and never recomputed on read or update |
| Self-correcting? | **No.** Fixing `compute_risk_score()` only corrects assessments created after the fix. Existing rows keep the inflated value |
| Data migration required | **Yes** |

### Migration convention discovered

- Directory: `migration/` (Diesel)
- Existing entries:
  - `2024-01-15-000001_create_sboms/{up.sql,down.sql}`
  - `2024-02-20-000002_create_assessments/{up.sql,down.sql}`
  - `2024-03-10-000003_add_severity_column/{up.sql,down.sql}`
- Naming convention: `YYYY-MM-DD-NNNNNN_description/` containing `up.sql` and
  `down.sql`, with a sequence number that increases.
- Next migration: `migration/<YYYY-MM-DD>-000004_fix_assessment_risk_score/`
  (`up.sql` + `down.sql`), where the date is the implementation date.

### How to correct existing values

- The `assessments` table does not store `total_deps` or `vulnerable_deps`, so the
  inputs cannot be read back from the same row.
- The stored value is `total / vulnerable`. The correct value is `vulnerable / total`,
  which is exactly `1 / stored`. So the existing rows can be fixed deterministically
  by taking the reciprocal:
  - `risk_score` finite and `> 0` → `1.0 / risk_score`
  - `risk_score = 'Infinity'` (from `vulnerable = 0`) → `0.0`
  - `risk_score = 'NaN'` (from `0 / 0`) → `0.0`
- Option: if dependency and vulnerability counts can be re-derived from the linked
  SBOM (`sbom_id` → `sboms`), recomputing from source data is the most accurate
  approach. The reciprocal is exact up to floating-point rounding and needs no extra
  joins, so it is the recommended default.
- The migration must ship in the **same release** as the code fix. Diesel runs each
  migration only once. If the code fix deployed after the migration, rows created in
  between would stay wrong; if the migration ran twice, it would re-invert values.

## Decomposition Guard (Step 6) check

There is one root cause (swapped operands in `compute_risk_score`). The data migration
is a consequence of that same defect being persisted, not a separate root cause. A
single Task is appropriate and the user does not need to be prompted.
