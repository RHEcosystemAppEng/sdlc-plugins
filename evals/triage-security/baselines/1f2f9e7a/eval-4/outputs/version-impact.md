# TC-8004 — Step 2: Version Impact Analysis

## 2.1 – Supportability matrix (loaded from local security-matrix data)

| Stream | Konflux repo | Versions |
|---|---|---|
| 2.1.x | rhtpa-release.0.3.z | 2.1.0 (`v0.3.8`), 2.1.1 (`v0.3.12`) |
| 2.2.x | rhtpa-release.0.4.z | 2.2.0 (`v0.4.5`), 2.2.1 (`v0.4.8`), 2.2.2 (retag of 2.2.1, `v0.4.8`), 2.2.3 (`v0.4.11`), 2.2.4 (`v0.4.12`) |

The matrix format is valid. The staleness warning was acknowledged in Step 0.3 (eval: proceed
anyway).

## 2.2 – Development stream

The eval data has no Jira version metadata, so no unreleased RHTPA version could be identified.
No development-stream row is included. In a live run this would come from
`getJiraIssueTypeMetaWithFields`, and the matching branch HEAD would be checked. 2.2.x already
ships h2 >= 0.4.8 from 2.2.0 onward, so a development stream branched from it would almost
certainly not be affected. This is an inference and has not been verified.

## 2.3 – Dependency versions (simulated `git show <tag>:Cargo.lock | grep -A2 'name = "h2"'`)

Fix threshold: h2 **< 0.4.8** is vulnerable. 0.4.8 is the fixed version.

## 2.4 – Version Impact Table

Version Impact for CVE-2026-33501 (h2 < 0.4.8):

| Stream | Version | Backend tag (pinned) | h2 | Affected? | Notes |
|--------|---------|----------------------|----|-----------|-------|
| 2.1.x | 2.1.0 | `v0.3.8`  | 0.4.5 | **YES** | 0.4.5 < 0.4.8 |
| 2.1.x | 2.1.1 | `v0.3.12` | 0.4.5 | **YES** | 0.4.5 < 0.4.8 |
| 2.2.x | 2.2.0 | `v0.4.5`  | 0.4.8 | NO | ships the fixed version |
| 2.2.x | 2.2.1 | `v0.4.8`  | 0.4.8 | NO | ships the fixed version |
| 2.2.x | 2.2.2 | `v0.4.8`  | —     | NO | retag of 2.2.1 (same as 2.2.1, lock check skipped) |
| 2.2.x | 2.2.3 | `v0.4.11` | 0.4.9 | NO | above the fix threshold |
| 2.2.x | 2.2.4 | `v0.4.12` | 0.4.9 | NO | above the fix threshold |

### Per-stream summary (mixed impact)

| Stream | Impact | Detail |
|---|---|---|
| **2.1.x** | **AFFECTED** (all versions) | Every 2.1.x release ships h2 0.4.5 (vulnerable) |
| **2.2.x** | **NOT AFFECTED** (all versions) | Every 2.2.x release ships h2 0.4.8 or 0.4.9 (patched) |

The impact differs by stream. The vulnerable dependency is only in the 2.1.x stream.

## 2.3.5 – Dependency chain context

```
Dependency chain for h2 (2.1.x):
  backend (workspace) → ... → h2 0.4.5
  Type: not determined from available evidence. h2 is normally pulled in
        transitively via hyper (e.g., reqwest → hyper → h2 or axum/tonic → hyper → h2).
        Confirm with `git show v0.3.12:Cargo.lock` / `cargo tree -i h2` before implementation.
  Profile: production assumed (HTTP/2 server/client stack, runtime dependency)
  Bumped to 0.4.8 at: 2.2.0 (backend v0.4.5); stayed at 0.4.5 throughout 2.1.x
```

The remediation task must check whether the dependency is direct or transitive. If it is
transitive, apply the two-tier approach: bump the direct dependency (hyper/reqwest) first. If that
is not viable, pin h2 >= 0.4.8 directly. No dev-only or feature-gate evidence was found, so the
standard priority applies and no `dev-dependency` label is added.

## 2.5 – Upstream fix check

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.1.x | Cargo | `release/0.3.z` | unknown (no data in eval; `git -C <rhtpa-backend> show release/0.3.z:Cargo.lock` not run) | not confirmed |
| 2.2.x | Cargo | `release/0.4.z` | not required (stream not affected; latest release `v0.4.12` ships 0.4.9) | YES (released) |

A fix on `release/0.3.z` is not confirmed, so the 2.1.x remediation uses the **upstream backport
plus downstream propagation** task pair. It does not use the dependency-bump variant.

Engineer confirmation of this table is required before Step 3 (assumed confirmed for the eval).
