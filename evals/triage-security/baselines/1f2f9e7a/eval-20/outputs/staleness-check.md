# Step 0.3 – Matrix Staleness Check (TC-8001)

## Mode

- Step 0.6: `FULLSEND_OUTPUT_DIR` absent, so this ran in **interactive mode** (eval simulation, no external calls).
- Step 0.7: skipped (interactive mode).

## Fixture evidence

| Item | Value |
|------|-------|
| Evaluation clock (current date for Step 0.3) | 2026-07-12T10:00:00Z |
| Matrix source | `security-matrix-mock.md` (holds both stream matrices) |
| `<!-- Last-Updated -->` timestamp | 2026-06-28T10:00:00Z |
| Computed matrix age | 14 days, 0 hours (exactly 14.0 days) |
| Staleness threshold | 14 days (default). Warn only if the matrix is **older than** 14 days |

## Per-stream result

| Stream | Konflux Release Repo | Last-Updated | Age | Stale (> 14 days)? | Result |
|--------|----------------------|--------------|-----|--------------------|--------|
| 2.1.x | git.example.com/rhtpa/rhtpa-release.0.3.z | 2026-06-28T10:00:00Z | 14 days | No | Proceed |
| 2.2.x | git.example.com/rhtpa/rhtpa-release.0.4.z | 2026-06-28T10:00:00Z | 14 days | No | Proceed |

## Outcome

**Matrix is fresh. No staleness warning raised.** The 14-day age is at the threshold,
not over it. The rule triggers only when the matrix is *older than* 14 days, so the
Refresh / Proceed / Stop prompt is not shown and triage continues straight to Step 1.

A timestamp was present, so the "no Last-Updated timestamp" advisory does not apply.
The matrix file was present, so the Step 2.1 missing-file fallback does not apply.

Note: the mock CLAUDE.md Version Streams table has no "Security Matrix Path" column.
Both streams use the single supplied fixture file and share its one Last-Updated
timestamp.
