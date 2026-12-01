# TC-8050 — Step 2: Version Impact Analysis

## 2.1 — Supportability Matrix (loaded from mock security-matrix)

| Stream | Version | backend tag | Notes |
|---|---|---|---|
| 2.1.x | 2.1.0 | v0.3.8 | |
| 2.1.x | 2.1.1 | v0.3.12 | |
| 2.2.x | 2.2.0 | v0.4.5 | |
| 2.2.x | 2.2.1 | v0.4.8 | |
| 2.2.x | 2.2.2 | v0.4.8 | backend retag of 2.2.1 |
| 2.2.x | 2.2.3 | v0.4.11 | |
| 2.2.x | 2.2.4 | v0.4.12 | |

## 2.2 — Development Stream

No unreleased Jira version data is available in this eval because `getJiraIssueTypeMetaWithFields` was not called. No development stream is in the matrix, and no branch-HEAD lock data was supplied. Branch-HEAD status is **not verified**. It is not assumed.

## 2.3 — Lock File Evidence (simulated `git show <tag>:Cargo.lock | grep -A2 'name = "criterion"'`)

Fix threshold: criterion < 0.5.2 is affected. This comes from the Jira description; Step 1.5 external sources were unavailable.

## 2.4 — Version Impact Table

```
Version Impact for CVE-2026-99001 (criterion < 0.5.2):
Issue scope: 2.2.x  ([rhtpa-2.2])
```

| Version | Stream | criterion | Affected? | Notes |
|---------|--------|-----------|-----------|-------|
| 2.1.0 | 2.1.x | 0.5.1 | YES (dev-only) | outside issue scope. Tag v0.3.8. |
| 2.1.1 | 2.1.x | 0.5.1 | YES (dev-only) | outside issue scope. Tag v0.3.12. |
| 2.2.0 | 2.2.x | 0.5.1 | YES (dev-only) | tag v0.4.5 |
| 2.2.1 | 2.2.x | 0.5.1 | YES (dev-only) | tag v0.4.8 |
| 2.2.2 | 2.2.x | — | YES (dev-only) | same as 2.2.1 (backend retag of v0.4.8). Lock check skipped. |
| 2.2.3 | 2.2.x | 0.5.1 | YES (dev-only) | tag v0.4.11 |
| 2.2.4 | 2.2.x | 0.5.1 | YES (dev-only) | tag v0.4.12 |
| dev (branch HEAD) | — | not verified | not verified | no development stream evidence available |

Every released version ships `criterion 0.5.1` in `Cargo.lock`, which falls inside the affected range (< 0.5.2). The crate is a `[dev-dependencies]` entry, so it is **not compiled into the production binary or container image**. The lock file lists it because Cargo.lock records the whole resolution graph, dev-dependencies included.

## 2.3.5 — Dependency Chain Context

```
Dependency chain for criterion:
  backend (workspace) → criterion (direct dev-dependency)
  Type: direct dependency
  Profile: dev-only ([dev-dependencies] in backend/Cargo.toml)
  NOT present in production builds — used for benchmarks only

First appeared: 2.1.0 (initial project setup)
Present in all versions (2.1.0 – 2.2.4)

Manifest evidence (backend/Cargo.toml, all versions):
  [dev-dependencies]
  criterion = "0.5.1"

Remediation: bump criterion to >= 0.5.2 in backend/Cargo.toml [dev-dependencies]
  and refresh Cargo.lock (direct dependency → simple version bump; no two-tier
  transitive strategy needed).
```

### Dependency scope decision tree result

| Check | Result |
|---|---|
| Scope | **Dev-only.** Cargo `[dev-dependencies]` is used for tests and benchmarks only and is NOT shipped. |
| Not affected / VEX close? | **No.** Dev-only deps are not closed as Not a Bug. They remain a supply chain risk, because a compromised dev dependency can inject code during builds, so remediation tasks are still created. |
| Feature-gated optional dependency prompt | Not applicable. This is not an `optional = true` feature-gated dependency. |
| Remediation modifications | Add the **`dev-dependency`** label. Set priority to **Normal** whatever the CVE severity, without inheriting it. Add the note: "This dependency is dev/build-only and is not shipped in production. Remediation priority is Normal (supply chain risk only)." |

## 2.5 — Upstream Fix Status

| Stream | Ecosystem | Repository | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|------------|-----------------|-----------------|--------|
| 2.2.x | Cargo | backend (rhtpa-backend) | release/0.4.z | not verified (no `git -C ... show release/0.4.z:Cargo.lock` data in the fixture) | Not confirmed |
| 2.1.x | Cargo | backend (rhtpa-backend) | release/0.3.z | not verified | Not confirmed |

The latest pinned tag in each stream (v0.4.12 and v0.3.12) still ships criterion 0.5.1, and there is no evidence that the upstream branch carries 0.5.2. Remediation therefore uses the **upstream backport + downstream propagation** path, not the dependency-bump variant. If a live check of `release/0.4.z` shows criterion >= 0.5.2, switch to the dependency-bump template.

---

# Steps 3–7 summary (proposed; no Jira calls made)

## Step 3 — Affects Versions Correction (scoped to 2.2.x)

| | Versions |
|---|---|
| PSIRT-assigned | RHTPA 2.2.0 |
| Lock-file evidence (2.2.x) | RHTPA 2.2.0, 2.2.1, 2.2.2, 2.2.3, 2.2.4 |
| Proposed correction | **Add** RHTPA 2.2.1, RHTPA 2.2.2, RHTPA 2.2.3, RHTPA 2.2.4. Keep RHTPA 2.2.0. |

Version IDs would be discovered at runtime through `getJiraIssueTypeMetaWithFields`. The change requires engineer confirmation, and the correction comment must include the Comment Footnote. 2.1.x versions are not added, because the issue is scoped to 2.2.x.

## Step 4 — Duplicate / Sibling Check

The JQL `project = TC AND issuetype = 10024 AND labels = CVE-2026-99001` was not executed. This eval has no sibling data. Step 4.3 (cross-CVE overlap) is skipped because the Upstream Affected Component field is not configured. A 2.1.x companion issue (`[rhtpa-2.1]`) may or may not exist, and Case A depends on that answer.

## Step 5 — Lifecycle Check

The product pages URL was not fetched. All 2.1.x and 2.2.x versions are treated as supported, as listed in the supportability matrix.

## Step 6 — Already Fixed

No resolved sibling data. No version ships criterion >= 0.5.2, so nothing is already fixed.

## Step 7 — Concurrent Triage

Skipped because the Upstream Affected Component custom field is not configured.

## Step 7.5 — Release Jira Orchestration (proposed)

- 2.2.x: find or create the Epic "RHTPA 2.2.5 Release Tasks" and its child Task "RHTPA 2.2.5 CVE triage". The next release version must be confirmed by the engineer and is not inferred here. Each creation needs individual confirmation.
- Cross-CVE dedup (7.5.3) cannot be evaluated without the Upstream Affected Component field. No dedup is applied.
