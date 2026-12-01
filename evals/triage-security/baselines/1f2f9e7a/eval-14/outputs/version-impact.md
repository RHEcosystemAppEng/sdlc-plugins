# TC-8005 Triage: Step 2 Version Impact Analysis

CVE-2026-40215: openssl-libs < 3.0.7-28.el9_4 (fixed in 3.0.7-28.el9_4). Ecosystem: RPM. Scope: stream 2.2.x.

The lock file data is simulated `git show <tag>:rpms.lock.yaml | grep 'openssl-libs'` output, taken from security-matrix-mock.md. The SBOM data is the simulated `cosign download sbom` comparison that the eval task supplied. `which cosign` returns `/usr/bin/cosign`, so cosign is available.

## 2.1: Supportability Matrix (loaded)

| Stream | Konflux repo | Versions | Notes |
|--------|--------------|----------|-------|
| 2.1.x | rhtpa-release.0.3.z | 2.1.0 (v0.3.8), 2.1.1 (v0.3.12) | Out of scope (cross-stream check only) |
| 2.2.x | rhtpa-release.0.4.z | 2.2.0 (v0.4.5), 2.2.1 (v0.4.8), 2.2.2 (build 0.4.9, retag of 2.2.1 / v0.4.8), 2.2.3 (v0.4.11), 2.2.4 (v0.4.12) | **In scope** |

Matrix staleness: last updated on 2026-06-28, 156 days ago. The engineer was warned and chose to proceed.

## 2.2: Development stream

The mock data contains no unreleased RHTPA Jira versions, and 2.2.x is the latest configured stream (it has no forward pointer). No development stream could be identified, so the branch-HEAD check is **not determined**. A real run would call `getJiraIssueTypeMetaWithFields`. The engineer should confirm whether an unreleased version (for example 2.3.0 or 3.0) exists.

## 2.4: Version Impact Table

Version Impact for CVE-2026-40215 (openssl-libs < 3.0.7-28.el9_4):

| Version | Tag | openssl-libs (rpms.lock.yaml) | Affected? | Notes |
|---------|-----|-------------------------------|-----------|-------|
| 2.2.0 | v0.4.5 | 3.0.7-25.el9_3 | **YES** | Lock file: explicit install. SBOM: base image. **Disputed** |
| 2.2.1 | v0.4.8 | 3.0.7-27.el9_4 | **YES** | Lock file: explicit install. SBOM: base image. **Disputed** |
| 2.2.2 | v0.4.9 | 3.0.7-27.el9_4 | **YES** | Same as 2.2.1 (retag of v0.4.8). Lock check skipped and result carried forward. Disputed |
| 2.2.3 | v0.4.11 | 3.0.7-28.el9_4 | NO | Already at the fixed version |
| 2.2.4 | v0.4.12 | 3.0.7-28.el9_4 | NO | Already at the fixed version |
| dev | n/a | not determined | not determined | No development stream identified (see 2.2) |

Cross-stream check (2.1.x, outside this issue's scope; used for Case A only):

| Version | Tag | openssl-libs (rpms.lock.yaml) | Affected? | Notes |
|---------|-----|-------------------------------|-----------|-------|
| 2.1.0 | v0.3.8 | 3.0.7-24.el9 | YES | Outside scope. Track through a companion issue or a preemptive task |
| 2.1.1 | v0.3.12 | 3.0.7-24.el9 | YES | Outside scope. Track through a companion issue or a preemptive task |

No SBOM comparison data was supplied for 2.1.x or for 2.2.3/2.2.4. Those versions are either out of scope or not affected, so no dependency chain is traced for them.

## 2.3.5: Dependency Chain Context (with SBOM verification inline)

SBOM verification ran because `which cosign` returned `/usr/bin/cosign`. The final image SBOM was compared against the base image SBOM.

```
Dependency chain for openssl-libs (RPM) — 2.2.0 (tag v0.4.5):
  rpms.lock.yaml: present (openssl-libs 3.0.7-25.el9_3) → explicit install
  SBOM verification: present in both final and base image SBOMs → base image (disagrees with lock file)
  Origin: explicit install (disputed — SBOM comparison suggests base image; investigate manually)
```

```
Dependency chain for openssl-libs (RPM) — 2.2.1 (tag v0.4.8):
  rpms.lock.yaml: present (openssl-libs 3.0.7-27.el9_4) → explicit install
  SBOM verification: present in both final and base image SBOMs → base image (disagrees with lock file)
  Origin: explicit install (disputed — SBOM comparison suggests base image; investigate manually)
```

```
Dependency chain for openssl-libs (RPM) — 2.2.2 (build 0.4.9, retag of 2.2.1 / v0.4.8):
  rpms.lock.yaml: present (openssl-libs 3.0.7-27.el9_4, same as 2.2.1) → explicit install
  SBOM verification: present in both final and base image SBOMs → base image (disagrees with lock file)
  Origin: explicit install (disputed — SBOM comparison suggests base image; investigate manually)
```

Side-by-side signal summary:

| Version | rpms.lock.yaml signal | SBOM signal (final vs base) | Agreement | Reported origin |
|---------|----------------------|-----------------------------|-----------|-----------------|
| 2.2.0 | Listed, so explicit install | In both SBOMs, so base image | **DISAGREE** | explicit install (disputed) |
| 2.2.1 | Listed, so explicit install | In both SBOMs, so base image | **DISAGREE** | explicit install (disputed) |
| 2.2.2 | Listed, so explicit install (same as 2.2.1) | In both SBOMs, so base image | **DISAGREE** | explicit install (disputed) |

> WARNING: The SBOM classification disagrees with rpms.lock.yaml for 2.2.0, 2.2.1, and 2.2.2. The lock file says **explicit install**, but the SBOM comparison says **base image**. Investigate manually.

rpms.lock.yaml remains the primary signal. The SBOM comparison supplements the lock file result but never overrides it, so the reported origin is **explicit install (disputed)**, not UNRESOLVED. A likely explanation is that openssl-libs is pinned explicitly in rpms.in.yaml/rpms.lock.yaml *and* also ships in the base image (ubi9 / ubi9-minimal), so the explicit pin layers over the base-image copy. The engineer should confirm this before closing.

Introduction point: openssl-libs is in rpms.lock.yaml for every 2.2.x version and for 2.1.x, so its origin does not change across versions. The version bumps go from 3.0.7-25.el9_3 (2.2.0) to 3.0.7-27.el9_4 (2.2.1/2.2.2) to 3.0.7-28.el9_4 (2.2.3+, fixed).

Base image reference: the Dockerfile `FROM` line was not inspected in this eval because `git show` is prohibited. The origin is reported as explicit install, so the base image reference is supplementary. Because of the dispute, the remediation task should still record the reference so the engineer can check whether the base image also needs a bump.

Remediation (per stream 2.2.x, system package, 1 task): in the Konflux release repo rhtpa-release.0.4.z, update openssl-libs to >= 3.0.7-28.el9_4 in rpms.in.yaml / rpms.lock.yaml. Investigate the SBOM disagreement before closing, and verify that the base image layer does not still carry a vulnerable openssl-libs. Note that released versions 2.2.3 and later already ship 3.0.7-28.el9_4, so the 2.2.x stream HEAD is likely fixed already. In that case the remediation reduces to confirming that the fix is in the next z-stream release and that 2.2.0 through 2.2.2 are superseded.

## 2.5: Upstream fix status

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.2.x | RPM | — (none configured) | n/a | n/a. RPM is fixed in the Konflux release repo. The latest released build (2.2.4 / v0.4.12) already ships 3.0.7-28.el9_4 |

## Proposed downstream actions (for engineer confirmation; not executed)

- **Step 3, Affects Versions correction**: change the PSIRT-assigned value "RHTPA 2.0.0" to **RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2**. The issue is scoped to 2.2.x, and 2.0.0 is not a configured stream.
- **Case A, cross-stream impact**: stream 2.1.x (2.1.0 and 2.1.1, both at 3.0.7-24.el9) is also affected. Post a cross-stream comment. If no sibling `[rhtpa-2.1]` CVE issue exists, create a preemptive 2.1.x task (label `security-preemptive`, link type Related).
- **Case B**: create 1 remediation task for 2.2.x (Konflux repo rhtpa-release.0.4.z, RPM update), linked to TC-8005 with Depend. Include the disputed-origin note and the dependency chain above.
