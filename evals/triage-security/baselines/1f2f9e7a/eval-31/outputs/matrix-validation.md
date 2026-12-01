# Step 2.1.1 — Matrix Format Validation: TC-8001

**Issue**: TC-8001 — CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2]
**Issue stream scope**: `[rhtpa-2.2]` -> stream **2.2.x** (Konflux release repo `git.example.com/rhtpa/rhtpa-release.0.4.z`, local path `/home/dev/repos/rhtpa-release.0.4.z`)
**Matrix file validated**: `security-matrix.md` for stream 2.2.x (eval fixture: `evals/triage-security/files/security-matrix-wrong-columns-mock.md`)
**Canonical template**: `docs/templates/security-matrix.template.md`
**Mode**: Interactive (`FULLSEND_OUTPUT_DIR` is not set)

---

## Template reference (extracted)

**Required section headings** (enforced):
- `## Supportability Matrix`
- `### Source Pinning Method`
- `## Ecosystem Mappings`
- `## Forward Pointer`

(`## Version Stream` is informational only and is not enforced.)

**Ecosystem Mappings columns** (exact names, in this order):

`Ecosystem | Repository | Lock File | Check Command | Upstream Branch`

---

## Check results

### Check 1: Required sections present: PASS

| Required Section | Present in matrix | Result |
|---|---|---|
| `## Supportability Matrix` | Yes | PASS |
| `### Source Pinning Method` | Yes | PASS |
| `## Ecosystem Mappings` | Yes | PASS |
| `## Forward Pointer` | Yes | PASS |

### Check 2: Ecosystem Mappings column structure: FAIL (warning)

The column count matches (5 expected, 5 actual), but four of the five column names
differ from the template.

| Position | Expected (template) | Actual (matrix) | Match |
|---|---|---|---|
| 1 | `Ecosystem` | `Ecosystem` | Yes |
| 2 | `Repository` | `Repo` | **No** |
| 3 | `Lock File` | `Lock File Path` | **No** |
| 4 | `Check Command` | `Command` | **No** |
| 5 | `Upstream Branch` | `Branch` | **No** |

**Diff (expected vs actual):**

```diff
- | Ecosystem | Repository | Lock File      | Check Command | Upstream Branch |
+ | Ecosystem | Repo       | Lock File Path | Command       | Branch          |
```

### Check 3: Table parsability: PASS

| Table | Header row | Separator row (`---`) | Data rows | Result |
|---|---|---|---|---|
| Supportability Matrix | Yes (`Version \| Build \| Build Date \| backend \| Notes`) | Yes | 2 (2.2.0, 2.2.1) | PASS |
| Ecosystem Mappings | Yes | Yes | 1 (Cargo) | PASS |

(Supportability Matrix column names are product-specific, so only parsability is checked.
Their names are not compared with the template.)

---

## Auto-repairs

**None applied.** No auto-fixable issues were found: Forward Pointer is present, and the
column headers have no extra whitespace. Renamed columns are **not** auto-repairable. The
matrix file was not changed.

---

## Warnings (cannot auto-repair; user decision required)

> ⚠️ Matrix file `security-matrix.md` (stream 2.2.x, `/home/dev/repos/rhtpa-release.0.4.z`) has unexpected Ecosystem Mappings columns.
> Expected: `Ecosystem | Repository | Lock File | Check Command | Upstream Branch`
> Actual: `Ecosystem | Repo | Lock File Path | Command | Branch`

---

## Validation outcome: **Warnings**

> Matrix validation found issues that cannot be auto-repaired.
>
> 1. Continue with partial data (skip streams with critical warnings)
> 2. Abort triage to fix the matrix files first
>
> Choose (1/2):

**Triage is paused at Step 2.1.1 until the engineer chooses.** Version aggregation
(the rest of Step 2.1), Step 2.2 onward, and every Jira mutation are on hold until then.

Notes for the decision:
- The 2.2.x stream is the only stream in scope for TC-8001. Its Ecosystem Mappings
  row (Cargo / backend / `Cargo.lock` / `git show <tag>:Cargo.lock` / `release/0.4.z`)
  feeds the lock-file inspection (Step 2.3) and the upstream fix check (Step 2.5) for
  quinn-proto. The columns are mismatched, so the skill cannot reliably map these
  fields by name.
- Recommended fix: rename the Ecosystem Mappings header in the matrix file to
  `| Ecosystem | Repository | Lock File | Check Command | Upstream Branch |` and then
  re-run triage.

## Additional observations (outside Step 2.1.1 scope)

- **Step 0.3 staleness**: `<!-- Last-Updated: 2026-06-28T10:00:00Z -->` is 156 days old
  as of 2026-12-01, which exceeds the 14-day threshold. The engineer would also be offered
  Refresh / Proceed / Stop for this stream.
- The matrix has no `#### Container Images` section. That gap belongs to on-demand
  matrix population, not to the Step 2.1.1 format checks.
- No matrix fixture was supplied for stream 2.1.x, so it was not validated here.
