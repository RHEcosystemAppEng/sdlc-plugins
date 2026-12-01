# Matrix Format Validation — TC-8001 (Step 2.1.1)

**Issue**: TC-8001 — CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2]
**Execution mode**: interactive (`FULLSEND_OUTPUT_DIR` absent). Eval run, so no Jira, Git or external calls were made.
**Issue stream scope**: `[rhtpa-2.2]` maps to stream **2.2.x** (Konflux release repo `git.example.com/rhtpa/rhtpa-release.0.4.z`)
**Canonical template**: `docs/templates/security-matrix.template.md`
**Matrix under validation**: `evals/triage-security/files/security-matrix-missing-section-mock.md` (stream 2.2.x, `rhtpa-release.0.4.z`)

## Pre-checks (context)

- **Step 0 — Configuration**: All required sections are present: Repository Registry, Jira Configuration (Project key TC, Cloud ID), Code Intelligence, and Security Configuration (Product Lifecycle, Version Streams, Source Repositories). PASS.
- **Step 0.3 — Staleness**: `Last-Updated: 2026-06-28T10:00:00Z`. That is **156 days old** as of 2026-12-01, past the 14-day threshold. Interactive mode would offer: Refresh now / Proceed anyway / Stop. The rest of this eval assumes "Proceed anyway" so that format validation can run.

## Template-derived requirements

Required section headings. These are the `##`/`###` headings from the template. `## Version Stream` is informational only and is not enforced.

1. `## Supportability Matrix`
2. `## Ecosystem Mappings`
3. `### Source Pinning Method`
4. `## Forward Pointer`

Expected Ecosystem Mappings columns, in order:
`Ecosystem | Repository | Lock File | Check Command | Upstream Branch`

## Check 1 — Required sections present

| Required section | Present in matrix? | Result |
|---|---|---|
| `## Supportability Matrix` | Yes | PASS |
| `## Ecosystem Mappings` | **No**. The heading is absent from the file. | **FAIL (critical)** |
| `### Source Pinning Method` | Yes | PASS |
| `## Forward Pointer` | Yes ("This is the latest stream — no forward pointer.") | PASS |
| `## Version Stream` (informational, not enforced) | Yes | n/a |

## Check 2 — Ecosystem Mappings column structure

| Expected columns | Actual columns | Result |
|---|---|---|
| `Ecosystem \| Repository \| Lock File \| Check Command \| Upstream Branch` | *(none, because the section is missing)* | **Cannot validate**. Blocked by the missing section. |

Supportability Matrix columns (`Version | Build | Build Date | backend | Notes`) are product-specific. Only parsability is checked, not the column names.

## Check 3 — Table parsability

| Table | Header row | Separator row | Data rows | Result |
|---|---|---|---|---|
| Supportability Matrix | Yes | Yes (`---`) | 2 (2.2.0, 2.2.1) | PASS |
| Ecosystem Mappings | No table, because the section is missing | — | — | **FAIL**. No table exists. |

## Auto-repair evaluation

| Issue | Auto-repairable? | Action |
|---|---|---|
| Missing `## Ecosystem Mappings` | **No**. It is a critical section, and the ecosystem, lock file, check command and upstream branch values cannot be inferred. Inventing them would break the "Do NOT fabricate data" guardrail. | None. Warning issued. |
| Missing `## Forward Pointer` | n/a (present) | None |
| Whitespace in column headers | n/a (none detected) | None |

No matrix file was modified.

## Warnings

> ⚠️ Matrix file `evals/triage-security/files/security-matrix-missing-section-mock.md` is missing required section `## Ecosystem Mappings`.
> This stream cannot be processed.

Impact: stream **2.2.x** is halted. Without Ecosystem Mappings, the skill cannot determine:
- whether the Cargo ecosystem (quinn-proto) is supported for this stream (ecosystem detection in Step 1)
- the lock file (for example `Cargo.lock`) and check command needed for the Step 2.3 lock file inspection at pinned commits (`v0.4.5`, `v0.4.8`)
- the Upstream Branch needed for the Step 2.5 upstream fix check

## Validation result: **WARNINGS** (non-repairable)

Matrix validation found issues that cannot be auto-repaired.

1. Continue with partial data (skip streams with critical warnings)
2. Abort triage to fix the matrix files first

Choose (1/2):

### Consequence of each choice

- **Option 1 (continue)**: Stream 2.2.x is excluded from aggregation. TC-8001 is scoped to `[rhtpa-2.2]`, which is exactly this stream. No version impact evidence could then be produced for the issue's own stream, so Affects Versions correction (Step 3) and remediation (Step 8) cannot be evidence-based for 2.2.x. No matrix was supplied for the 2.1.x stream (`rhtpa-release.0.3.z`) in this eval, so it could not be validated either.
- **Option 2 (abort), recommended**: Add an `## Ecosystem Mappings` section to the 2.2.x matrix using the canonical template columns. For example, a Cargo row with Repository `backend` (rhtpa-backend), Lock File `Cargo.lock`, Check Command `git show <commit>:Cargo.lock`, and the correct upstream release branch. The engineer must confirm the real values, which must not be guessed. Also refresh the stale matrix (156 days old), for example via `/setup` Step 10.6. Then re-run `/sdlc-workflow:triage-security TC-8001`.

Triage pauses here until the engineer chooses.
