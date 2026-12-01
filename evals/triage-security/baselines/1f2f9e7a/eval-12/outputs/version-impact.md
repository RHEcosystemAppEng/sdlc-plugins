# Step 2 – Version Impact Analysis: CVE-2026-48901 (h2 < 0.4.8)

Fix threshold used: **h2 < 0.4.8** (enriched, cross-validated from MITRE + OSV.dev in Step 1.5;
the Jira description had no numeric range).

## 2.1 Supportability matrix

Loaded both streams from the security matrix (stale: last updated 2026-06-28; proceeding per Step 0.3).
Format check: Supportability Matrix, Ecosystem Mappings, Source Pinning Method, Forward Pointer all present; Ecosystem Mappings columns match template → Pass.

## 2.2 Development stream

No unreleased RHTPA Jira versions are available in the fixture data, and no development-branch
lock file data is provided. Development stream could not be determined — flagged for engineer
follow-up (not assumed). 2.2.x is the latest configured stream.

## 2.3 Lock file evidence (Cargo.lock, `git show <tag>:Cargo.lock | grep -A2 'name = "h2"'`, simulated)

## 2.4 Version Impact table

Version Impact for CVE-2026-48901 (h2 < 0.4.8):

| Stream | Version | Backend tag (pinned) | h2 | Affected? | Notes |
|--------|---------|----------------------|----|-----------|-------|
| 2.1.x | 2.1.0 | `v0.3.8`  | 0.4.5 | **YES** | 0.4.5 < 0.4.8 |
| 2.1.x | 2.1.1 | `v0.3.12` | 0.4.5 | **YES** | 0.4.5 < 0.4.8 |
| 2.2.x | 2.2.0 | `v0.4.5`  | 0.4.8 | NO | ships fixed version 0.4.8 |
| 2.2.x | 2.2.1 | `v0.4.8`  | 0.4.8 | NO | ships fixed version 0.4.8 |
| 2.2.x | 2.2.2 | `v0.4.8`  | —     | NO | same as 2.2.1 (backend retag of 2.2.1) |
| 2.2.x | 2.2.3 | `v0.4.11` | 0.4.9 | NO | |
| 2.2.x | 2.2.4 | `v0.4.12` | 0.4.9 | NO | |
| dev | — | branch HEAD | n/a | UNKNOWN | no development stream data in fixture |

### Summary

- **In-scope stream 2.2.x (TC-8030 `[rhtpa-2.2]`): NOT affected** — every 2.2.x release ships h2 >= 0.4.8.
- **Out-of-scope stream 2.1.x: AFFECTED** — 2.1.0 and 2.1.1 ship h2 0.4.5.
- PSIRT Affects Versions `RHTPA 2.2.0` is **incorrect**: 2.2.0 ships h2 0.4.8 (the fixed version).

Impact of enrichment: with only the Jira prose ("versions prior to the fix") no comparison was
possible. The enriched threshold `< 0.4.8` places the boundary exactly at the 2.2.0 version — a
naive inclusive reading (`<= 0.4.8`) would wrongly flag all of 2.2.0–2.2.2.

## 2.3.5 Dependency chain context (affected versions: 2.1.0, 2.1.1)

```
Dependency chain for h2:
  backend (workspace) → ... → h2 0.4.5
  Type: not determined — fixture provides only the lock-file version, no Cargo.toml /
        Cargo.lock dependency graph. h2 is commonly pulled transitively via hyper
        (e.g. reqwest/axum → hyper → h2), but this must be verified with
        `git show v0.3.12:Cargo.lock` / `cargo tree -i h2` before implementation.
  Profile: not determined (assumed production until verified; h2 is an HTTP/2 runtime crate)
  Present in: all versions of both streams (h2 0.4.5 in 2.1.x; 0.4.8/0.4.9 in 2.2.x)
```

## 2.5 Upstream fix status

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.1.x  | Cargo | `release/0.3.z` (backend) | not available in fixture | UNKNOWN — treat as not fixed |
| 2.2.x  | Cargo | `release/0.4.z` (backend) | >= 0.4.9 at latest release tag `v0.4.12` | YES (not affected) |

Because the 2.1.x upstream branch HEAD could not be verified, 2.1.x remediation uses the
**upstream backport + downstream propagation** pair (switch to the dependency-bump variant if
`git show release/0.3.z:Cargo.lock` shows h2 >= 0.4.8).

## Step 3 – Affects Versions Correction (proposed, requires confirmation)

Scoped to stream 2.2.x:

`Current: [RHTPA 2.2.0] → Proposed: [] (no 2.2.x version affected)`

Comment (proposed): "Corrected Affects Versions: [RHTPA 2.2.0] → [none]. Based on lock file analysis at pinned commits from security-matrix.md: all 2.2.x releases ship h2 >= 0.4.8 (fix threshold < 0.4.8 per MITRE/OSV). Scoped to stream 2.2.x per issue suffix." + Comment Footnote (triage-security). No ProdSec @mention (not configured).

## Steps 4–7 notes

- Step 4: no sibling Vulnerability issues for CVE-2026-48901 in fixture data → no duplicates; 2.1.x has no companion CVE Jira (assumed for eval; real triage must run the JQL).
- Step 4.3 / Step 7: Upstream Affected Component field not configured → skipped.
- Step 5: lifecycle data not provided; 2.1.x assumed in support (verify against product pages URL).
- Step 6: no resolved siblings → not already fixed.
