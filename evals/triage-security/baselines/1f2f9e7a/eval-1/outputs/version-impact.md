# TC-8001 — Version Impact Analysis (Step 2)

> Eval simulation. Lock-file versions come from the "Mock Lock File Data" section of
> `security-matrix-mock.md`, which stands in for
> `git show <tag>:Cargo.lock | grep -A2 'name = "quinn-proto"'` at each pinned tag. No
> `git show` was run.

## 2.1 – Supportability matrix loaded

Both configured Version Streams were read, covering every released version:

| Stream | Konflux release repo | Released versions | Cargo upstream branch |
|--------|----------------------|-------------------|-----------------------|
| 2.1.x | rhtpa-release.0.3.z | 2.1.0, 2.1.1 | `release/0.3.z` |
| 2.2.x | rhtpa-release.0.4.z | 2.2.0, 2.2.1, 2.2.2, 2.2.3, 2.2.4 | `release/0.4.z` |

The matrix is 156 days old (see the Step 0.3 warning). Releases after 2026-06-28 are not
included.

## 2.2 – Development stream

Finding the development stream requires the unreleased `RHTPA` Jira versions from
`getJiraIssueTypeMetaWithFields`. Jira was not queried, so **the development stream and its
branch-HEAD dependency version are unknown**. No value is assumed. In a live run the dev
stream would be checked at branch HEAD and added as a row below.

## 2.3 / 2.4 – Version Impact Table

Version Impact for **CVE-2026-31812 (quinn-proto < 0.11.14)**:

| Version | Stream | Pinned backend tag (matrix) | quinn-proto | Affected? | Notes |
|---------|--------|-----------------------------|-------------|-----------|-------|
| 2.1.0 | 2.1.x | `v0.3.8` | 0.11.9 | **YES** | Outside issue scope (2.1.x) |
| 2.1.1 | 2.1.x | `v0.3.12` | 0.11.9 | **YES** | Outside issue scope (2.1.x) |
| 2.2.0 | 2.2.x | `v0.4.5` | 0.11.9 | **YES** | |
| 2.2.1 | 2.2.x | `v0.4.8` | 0.11.12 | **YES** | |
| 2.2.2 | 2.2.x | `v0.4.8` (build 0.4.9) | — | **YES** | Retag of 2.2.1 (same as 2.2.1). Lock-file check skipped; result carried forward |
| 2.2.3 | 2.2.x | `v0.4.11` | 0.11.14 | NO | Ships the fixed version |
| 2.2.4 | 2.2.x | `v0.4.12` | 0.11.14 | NO | Ships the fixed version |
| dev (unreleased) | ? | branch HEAD | unknown | unknown | Needs a Jira unreleased-version lookup |

Every released version uses the pinned tag from the supportability matrix, never a branch
HEAD (Important Rule 13). All 7 matrix rows are listed (Important Rule 4).

**Summary**
- Affected within issue scope (2.2.x): **2.2.0, 2.2.1, 2.2.2**
- Not affected within scope: 2.2.3, 2.2.4 (already ship quinn-proto 0.11.14)
- Affected outside scope: **2.1.0, 2.1.1** (2.1.x stream; cross-stream, Case A)

## 2.3.5 – Dependency chain context

```
Dependency chain for quinn-proto:
  backend (workspace) → ... → quinn-proto
  Type: NOT DETERMINED. The mock evidence only has Cargo.lock versions. Classifying direct
        vs transitive needs `git show <tag>:Cargo.toml` (and the Cargo.lock dependency graph)
        for the backend workspace members.
  Profile: assumed production pending verification. quinn-proto is not under a
        [dev-dependencies] marker in the evidence provided. The dev-dependency decision
        tree applies only if Cargo.toml shows otherwise.
  Present in: every released tag checked (v0.3.8 → v0.4.12)
  Fixed at: v0.4.11 (2.2.3) moved quinn-proto 0.11.12 → 0.11.14
```

The remediation Tasks include both the direct and transitive (two-tier) approaches. The
implementer confirms which one applies.

## 2.5 – Upstream fix status

| Stream | Ecosystem | Upstream branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.2.x | Cargo | `release/0.4.z` | Not inspected (no `git show` allowed) | **Likely YES (unconfirmed)**. Tags `v0.4.11` and `v0.4.12` on this line already ship 0.11.14 |
| 2.1.x | Cargo | `release/0.3.z` | Not inspected | **Unknown / likely NO**. The latest tag `v0.3.12` still ships 0.11.9 |

Effect on remediation:
- **2.2.x:** the fix has already shipped in 2.2.3 and 2.2.4. The affected versions
  (2.2.0–2.2.2) are older z-stream releases. Before any Task is created, the engineer must
  check `git -C /home/dev/repos/rhtpa-backend show release/0.4.z:Cargo.lock`. If HEAD is
  ≥ 0.11.14, the dependency-bump variant applies, and the engineer may decide the stream is
  already remediated by upgrading to 2.2.3+. Step 8 sets out both choices.
- **2.1.x:** no evidence of a fix, so an upstream backport on `release/0.3.z` is needed.

**Engineer checkpoint:** review and confirm this table before Step 3.
