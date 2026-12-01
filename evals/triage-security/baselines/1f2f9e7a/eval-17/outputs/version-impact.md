# Step 2 – Version Impact Analysis: CVE-2026-31812 (quinn-proto < 0.11.14)

## 2.1 Matrix load

Two streams were loaded from the mock `security-matrix.md`: 2.1.x (rhtpa-release.0.3.z) and 2.2.x (rhtpa-release.0.4.z). The format check passed. Both streams have the Supportability Matrix, Source Pinning Method, Ecosystem Mappings, and Forward Pointer sections, and the Ecosystem Mappings columns match the template.

Ecosystem: **Cargo**. The lock file is `Cargo.lock` in repo `backend` (rhtpa-backend), read with the check command `git show <tag>:Cargo.lock`.

## 2.2 Development stream

No unreleased Jira version data is available in this eval, because `getJiraIssueTypeMetaWithFields` was not called. The development stream and its branch HEAD therefore cannot be identified or inspected. This gap is reported rather than filled with an assumed value.

## 2.3 / 2.4 Version impact table

Dependency versions come from the simulated `git show <tag>:Cargo.lock | grep -A2 'name = "quinn-proto"'` output provided in the mock matrix. Each version was checked at its pinned tag.

Version Impact for CVE-2026-31812 (quinn-proto < 0.11.14):

| Version | Stream | Pinned backend tag | quinn-proto | Affected? | Notes |
|---------|--------|--------------------|-------------|-----------|-------|
| 2.1.0 | 2.1.x | `v0.3.8` | 0.11.9 | **YES** | Outside issue scope (cross-stream) |
| 2.1.1 | 2.1.x | `v0.3.12` | 0.11.9 | **YES** | Outside issue scope (cross-stream) |
| 2.2.0 | 2.2.x | `v0.4.5` | 0.11.9 | **YES** | In scope |
| 2.2.1 | 2.2.x | `v0.4.8` | 0.11.12 | **YES** | In scope |
| 2.2.2 | 2.2.x | `v0.4.8` | — | **YES** | Same as 2.2.1 (backend retag of 2.2.1; lock check skipped and result carried forward) |
| 2.2.3 | 2.2.x | `v0.4.11` | 0.11.14 | NO | Ships fixed version |
| 2.2.4 | 2.2.x | `v0.4.12` | 0.11.14 | NO | Ships fixed version |
| dev | — | branch HEAD | not determined | not determined | No unreleased Jira version data available (see 2.2) |

### Dependency chain context (2.3.5)

```
Dependency chain for quinn-proto:
  backend (workspace) → ... → quinn-proto
  Type: NOT DETERMINED. Cargo.toml / full Cargo.lock dependency graph not
        available in the eval data, so direct vs transitive cannot be classified
        without fabricating.
  Profile: NOT DETERMINED. Treated as production (no evidence of a
           dev-/build-only scope), so the CVE priority is kept and no
           dev-dependency label is added.
  Present in all inspected tags (v0.3.8 through v0.4.12).
  Fix introduced: between v0.4.8 (0.11.12) and v0.4.11 (0.11.14).
```

The engineer should confirm the chain (for example with `cargo tree -i quinn-proto`) before implementation. The remediation tasks include both the direct and the transitive approach.

## 2.5 Upstream fix status

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.1.x | Cargo | `release/0.3.z` | not inspected (no mock data) | **Unknown → treated as not fixed**. Latest released tag `v0.3.12` ships 0.11.9 |
| 2.2.x | Cargo | `release/0.4.z` | not inspected (no mock data) | **Fix already released**. Tags `v0.4.11` and `v0.4.12` already ship 0.11.14 |

Remediation path per stream:
- **2.2.x**: the fix is already in the upstream branch lineage and has shipped in 2.2.3 and 2.2.4. This is the fix-available path: a dependency bump/verification task plus downstream propagation. In practice the latest 2.2.x release already includes the fix.
- **2.1.x**: no fix has been seen in the 0.3.z lineage. This is the upstream backport path: an upstream PR on `release/0.3.z` followed by a Konflux release repo update.

## Summary

- Issue scope is 2.2.x. Within it, **2.2.0, 2.2.1, and 2.2.2 are affected**; 2.2.3 and 2.2.4 are not.
- Cross-stream impact: **2.1.0 and 2.1.1 (2.1.x) are also affected**.
- **Step 3, Affects Versions correction (proposed):** the PSIRT value `RHTPA 2.0.0` is wrong. No 2.0.x stream is configured, and the lock file evidence does not support it. Proposed replacement: **RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2**, limited to the scoped stream. Version IDs would be discovered dynamically, and the change needs engineer confirmation.

The engineer reviews and confirms this table before Step 3.
