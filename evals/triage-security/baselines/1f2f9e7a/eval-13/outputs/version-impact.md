# Step 2 – Version Impact Analysis: TC-8001 (CVE-2026-31812)

## 2.1 – Supportability Matrix Loaded

| Stream | Konflux Release Repo | Versions |
|--------|----------------------|----------|
| 2.1.x | rhtpa-release.0.3.z | 2.1.0 (`v0.3.8`), 2.1.1 (`v0.3.12`) |
| 2.2.x | rhtpa-release.0.4.z | 2.2.0 (`v0.4.5`), 2.2.1 (`v0.4.8`), 2.2.2 (`v0.4.8`, backend retag of 2.2.1), 2.2.3 (`v0.4.11`), 2.2.4 (`v0.4.12`) |

Format validation passed. Supportability Matrix, Ecosystem Mappings (with the expected 5 columns), Source Pinning Method and Forward Pointer are all present in both streams.

## 2.2 – Development Stream

No Jira version metadata (`getJiraIssueTypeMetaWithFields`) was available in the eval inputs, so I could not identify an unreleased RHTPA version. No development-stream row is included. **In a live run I would confirm the unreleased version and check its branch HEAD.**

## 2.3 / 2.4 – Version Impact Table

The values below come from the simulated `git show <tag>:Cargo.lock | grep -A2 'name = "quinn-proto"'` output in the mock matrix. Released versions use their pinned tags only.

Version Impact for CVE-2026-31812 (quinn-proto < 0.11.14):

| Version | Stream | Backend tag | quinn-proto | Affected? | Notes |
|---------|--------|-------------|-------------|-----------|-------|
| 2.1.0 | 2.1.x | `v0.3.8` | 0.11.9 | **YES** | outside issue scope (cross-stream) |
| 2.1.1 | 2.1.x | `v0.3.12` | 0.11.9 | **YES** | outside issue scope (cross-stream) |
| 2.2.0 | 2.2.x | `v0.4.5` | 0.11.9 | **YES** | |
| 2.2.1 | 2.2.x | `v0.4.8` | 0.11.12 | **YES** | |
| 2.2.2 | 2.2.x | `v0.4.8` | — | **YES** | same as 2.2.1 (backend retag of 2.2.1; lock file check skipped) |
| 2.2.3 | 2.2.x | `v0.4.11` | 0.11.14 | NO | ships the fixed version |
| 2.2.4 | 2.2.x | `v0.4.12` | 0.11.14 | NO | ships the fixed version |

Summary:
- **In scope (2.2.x):** 2.2.0, 2.2.1 and 2.2.2 are affected. 2.2.3 and later already ship quinn-proto 0.11.14.
- **Cross-stream (2.1.x):** 2.1.0 and 2.1.1 are affected. Every 2.1.x release ships 0.11.9.
- PSIRT's Affects Versions value (`RHTPA 2.0.0`) is wrong. No 2.0.x stream exists in the matrix.

### 2.3.5 – Dependency Chain Context

```
Dependency chain for quinn-proto (Cargo):
  backend (rhtpa-backend workspace) → ... → quinn-proto
  Type: UNDETERMINED. The eval only supplied Cargo.lock version data.
        Cargo.toml manifests and the lock file dependency graph were not
        available, so direct vs. transitive cannot be confirmed. quinn-proto is
        usually pulled in transitively (e.g. via quinn / an HTTP/3 or QUIC
        client), but this is NOT asserted as evidence.
  Profile: assumed production (no evidence of a dev-/build-only scope).
           Severity-based priority applies. No dev-dependency label.
  Introduction point: present in every supported version (2.1.0 onward).
  Fix introduced: 2.2.3 (backend v0.4.11 bumped quinn-proto 0.11.12 → 0.11.14).
```

Remediation path: if quinn-proto is a direct dependency, bump it to >= 0.11.14. If it is transitive, first bump the direct dependency that pulls it in. If that is not viable, pin it with `cargo add quinn-proto@0.11.14`.

## 2.5 – Upstream Fix Status

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.1.x | Cargo | `release/0.3.z` | not provided in eval data (latest release tag `v0.3.12` = 0.11.9) | **NO** (no evidence of a fix; treated as not fixed) |
| 2.2.x | Cargo | `release/0.4.z` | not provided in eval data (latest release tags `v0.4.11` and `v0.4.12` = 0.11.14) | **YES** (the fix is already on the branch and shipped in 2.2.3 and 2.2.4) |

Remediation path per stream:
- **2.1.x:** not fixed upstream. Use an **upstream backport** on `release/0.3.z`, then **downstream propagation** in rhtpa-release.0.3.z.
- **2.2.x:** fixed upstream. Use the **dependency bump** variant: confirm or bump on `release/0.4.z`, then **downstream propagation** in rhtpa-release.0.4.z. Note that released 2.2.3 and 2.2.4 already contain the fix. Remaining exposure is limited to the older 2.2.0–2.2.2 builds, so the engineer should confirm whether a new 2.2.x build is still wanted (see remediation.md).

---

## Steps 3–7 (summary of decisions feeding Step 8)

### Step 3 – Affects Versions Correction (scoped to 2.2.x)

```
Current:  [RHTPA 2.0.0]
Proposed: [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]
```
- RHTPA 2.0.0 does not exist in the supportability matrix, so PSIRT's version is wrong.
- 2.1.0 and 2.1.1 are left out because they belong to stream 2.1.x (Case A).
- Version IDs would be resolved at runtime with `getJiraIssueTypeMetaWithFields(projectIdOrKey: "TC", issueTypeId: "10024")`. None are hardcoded. Any matrix version without a Jira version would be flagged for the project admin.
- After confirmation: `edit_issue(TC-8001, versions=[...])`, then post this correction comment with the footnote (no ProdSec @mention, because none is configured):
  > Corrected Affects Versions: [RHTPA 2.0.0] → [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]. Based on lock file analysis at pinned commits from security-matrix.md. Scoped to stream 2.2.x per issue suffix.
  > ---
  > This comment was AI-generated by sdlc-workflow/triage-security v0.14.1.

### Step 4 – Duplicates / Siblings
- JQL: `project = TC AND labels = 'CVE-2026-31812' AND issuetype = 10024 AND key != TC-8001`
- No sibling data is in the eval inputs, so this is treated as **no siblings found**. There are no same-stream duplicates and no 2.1.x companion tracker.
- 4.3 cross-CVE overlap: skipped (Upstream Affected Component field not configured).
- 4.4 preemptive reconciliation: no existing preemptive tasks in the inputs.

### Step 5 – Lifecycle
- The lifecycle page (https://access.example.com/product-life-cycle/rhtpa) was not fetched in the eval. All affected versions are assumed supported. **Verify in a live run.**

### Step 6 – Already Fixed
- No resolved siblings, so I proceed to Step 8.

### Step 7 – Concurrent Triage
- Skipped (Upstream Affected Component field not configured).

### Step 7.5 – Release Jira (non-preemptive tasks only, stream 2.2.x)
- Search: `project = TC AND issuetype = Epic AND summary ~ 'RHTPA 2.2' AND summary ~ 'Release Tasks' ORDER BY created DESC`
- No result data is available. Proposed default: **"RHTPA 2.2.5 Release Tasks"** Epic (next patch after 2.2.4), with child Task **"RHTPA 2.2.5 CVE triage"**. Each needs individual confirmation and gets a digest comment after creation.
- 7.5.3 dedup: skipped (field not configured).
- 2.1.x preemptive tasks are not linked to release Jira (preemptive tasks are excluded).
