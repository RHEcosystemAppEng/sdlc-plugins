# Step 2.1.1 — Matrix Format Validation (TC-8001)

**Issue**: TC-8001 — CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2]
**Mode**: Interactive (FULLSEND_OUTPUT_DIR not set) — Step 2.1.1 applies
**Canonical template**: `docs/templates/security-matrix.template.md`
**Matrix source**: `security-matrix-mock.md` (contains two stream matrices: 2.1.x and 2.2.x; each validated independently)

## Template extraction

**Required section headings** (the four enforced headings per Step 2.1.1):

1. `## Supportability Matrix`
2. `### Source Pinning Method`
3. `## Ecosystem Mappings`
4. `## Forward Pointer`

`## Version Stream` is informational and not enforced. (`#### Container Images` is a level-4 heading and is not part of the `##`/`###` extraction; its absence falls under on-demand population, not format validation.)

**Expected Ecosystem Mappings columns** (exact names, exact order):

`Ecosystem | Repository | Lock File | Check Command | Upstream Branch`

---

## Stream 2.1.x — `rhtpa-release.0.3.z` (Local Path `/home/dev/repos/rhtpa-release.0.3.z`)

### Check 1 — Required sections present

| Required heading | Present | Notes |
|---|---|---|
| `## Supportability Matrix` | YES | |
| `### Source Pinning Method` | YES | |
| `## Ecosystem Mappings` | YES | |
| `## Forward Pointer` | YES | "Next stream: `2.2.x` at `git.example.com/rhtpa/rhtpa-release.0.4.z`" |
| `## Version Stream` (informational) | YES | Not enforced |

### Check 2 — Ecosystem Mappings column structure

| Position | Expected | Actual | Match |
|---|---|---|---|
| 1 | Ecosystem | Ecosystem | YES |
| 2 | Repository | Repository | YES |
| 3 | Lock File | Lock File | YES |
| 4 | Check Command | Check Command | YES |
| 5 | Upstream Branch | Upstream Branch | YES |

Column count: 5 expected / 5 actual. No extra whitespace in headers.

### Check 3 — Table parsability

| Table | Header row | Separator row (`---`) | Data rows | Parsable |
|---|---|---|---|---|
| Supportability Matrix | YES (`Version \| Build \| Build Date \| backend \| Notes`) | YES | 2 (2.1.0, 2.1.1) | YES |
| Ecosystem Mappings | YES | YES | 2 (Cargo, RPM) | YES |

Supportability Matrix column names are product-specific and not compared against the template (only parsability is checked).

### Auto-repairs

None required (Forward Pointer present; no header whitespace issues).

### Warnings

None.

### Result: **PASS** — proceed silently

---

## Stream 2.2.x — `rhtpa-release.0.4.z` (Local Path `/home/dev/repos/rhtpa-release.0.4.z`)

### Check 1 — Required sections present

| Required heading | Present | Notes |
|---|---|---|
| `## Supportability Matrix` | YES | |
| `### Source Pinning Method` | YES | |
| `## Ecosystem Mappings` | YES | |
| `## Forward Pointer` | YES | "This is the latest stream — no forward pointer." |
| `## Version Stream` (informational) | YES | Not enforced |

### Check 2 — Ecosystem Mappings column structure

| Position | Expected | Actual | Match |
|---|---|---|---|
| 1 | Ecosystem | Ecosystem | YES |
| 2 | Repository | Repository | YES |
| 3 | Lock File | Lock File | YES |
| 4 | Check Command | Check Command | YES |
| 5 | Upstream Branch | Upstream Branch | YES |

Column count: 5 expected / 5 actual. No extra whitespace in headers.

### Check 3 — Table parsability

| Table | Header row | Separator row (`---`) | Data rows | Parsable |
|---|---|---|---|---|
| Supportability Matrix | YES (`Version \| Build \| Build Date \| backend \| Notes`) | YES | 5 (2.2.0, 2.2.1, 2.2.2, 2.2.3, 2.2.4) | YES |
| Ecosystem Mappings | YES | YES | 2 (Cargo, RPM) | YES |

### Auto-repairs

None required.

### Warnings

None.

### Result: **PASS** — proceed silently

---

## Validation Summary

| Stream | Matrix | Sections | Ecosystem Mappings columns | Tables parsable | Auto-repairs | Warnings | Result |
|---|---|---|---|---|---|---|---|
| 2.1.x | rhtpa-release.0.3.z | 4/4 | Match | YES | 0 | 0 | PASS |
| 2.2.x | rhtpa-release.0.4.z | 4/4 | Match | YES | 0 | 0 | PASS |

**Outcome**: All matrix files pass format validation. No user prompt is required (Pass → proceed silently). Both streams are included in the aggregated working matrix (7 versions total: 2.1.0, 2.1.1, 2.2.0, 2.2.1, 2.2.2 [backend retag of 2.2.1], 2.2.3, 2.2.4). No local `security-matrix.md` writes were proposed or performed.

## Related observations (outside Step 2.1.1 scope, for the engineer)

- **Staleness (Step 0.3)**: `<!-- Last-Updated: 2026-06-28T10:00:00Z -->` is 156 days old as of 2026-12-01, which exceeds the 14-day threshold. In a live run the engineer would be offered Refresh now / Proceed anyway / Stop before Step 2. This eval assumes "Proceed anyway".
- **Container Images**: neither stream includes the template's `#### Container Images` table. That is not a Step 2.1.1 format failure. It is an on-demand population trigger: a live run would research image evidence and propose a complete update, written only after engineer confirmation and the Local matrix write safety checks. No such write was made here.
- **Security Configuration**: the Version Streams table in the mock CLAUDE.md has no `Security Matrix Path` column, so the matrices were taken from the supplied mock file and not from configured per-stream paths.
