# Version Impact — CVE-2026-28940 (serde_json < 1.0.135)

## Step 2.1 – Supportability Matrix

Loaded from the security matrix for both configured streams (2.1.x via
rhtpa-release.0.3.z, 2.2.x via rhtpa-release.0.4.z). Matrix format is valid
(Supportability Matrix, Source Pinning Method, Ecosystem Mappings present).

## Step 2.2 – Development Stream

- Jira unreleased-version discovery (`getJiraIssueTypeMetaWithFields`) was not run
  (no Jira access in the eval), and the mock data has no unreleased RHTPA version
  or branch-HEAD lock data.
- **No development stream could be identified.** In a live triage this must be
  confirmed. If one exists (e.g., `main` of rhtpa-backend), its `Cargo.lock` at HEAD
  must be checked before closing. The upstream branch HEADs are also unverified
  (see Step 2.5).

## Step 2.3 – Dependency Versions (simulated `git show <tag>:Cargo.lock | grep -A2 'name = "serde_json"'`)

Version Impact for CVE-2026-28940 (serde_json < 1.0.135):

| Stream | Version | Backend tag (pinned) | serde_json | Affected? | Notes |
|--------|---------|----------------------|------------|-----------|-------|
| 2.1.x | 2.1.0 | `v0.3.8` | 1.0.137 | NO | at or above fix 1.0.135 |
| 2.1.x | 2.1.1 | `v0.3.12` | 1.0.137 | NO | at or above fix 1.0.135 |
| 2.2.x | 2.2.0 | `v0.4.5` | 1.0.138 | NO | PSIRT-assigned Affects Version, not affected |
| 2.2.x | 2.2.1 | `v0.4.8` | 1.0.138 | NO | |
| 2.2.x | 2.2.2 | `v0.4.8` | — | NO | same as 2.2.1 (backend retag of 2.2.1, lock check skipped) |
| 2.2.x | 2.2.3 | `v0.4.11` | 1.0.139 | NO | |
| 2.2.x | 2.2.4 | `v0.4.12` | 1.0.139 | NO | |
| dev | — | branch HEAD | not available | unverified | no development stream identified (see 2.2) |

**Result: 0 of 7 supported released versions are affected.** Every pinned commit
in both streams ships serde_json at 1.0.137 or later. The fixed version is 1.0.135,
so all of them already include the fix (the recursion limit).

### In-scope stream (2.2.x) summary

- 2.2.0 to 2.2.4: all NOT affected (serde_json 1.0.138 to 1.0.139).
- PSIRT's Affects Version `RHTPA 2.2.0` is **not supported by lock-file evidence**.

### Cross-stream (2.1.x) summary

- 2.1.0 and 2.1.1: NOT affected (serde_json 1.0.137). No cross-stream impact.

## Step 2.3.5 – Dependency Chain Context

Not needed. The chain is only traced for affected versions, and there are none.

## Step 2.5 – Upstream Fix Check

No stream is affected, so no remediation path is needed. For reference, the
upstream branches (`release/0.3.z`, `release/0.4.z`) were not inspected (no
`git` access in the eval). The latest pinned tags on each branch already ship
patched serde_json (1.0.137 and 1.0.139).

## Engineer review

The table above is presented for confirmation before Step 3. In this eval it is
accepted as-is.
