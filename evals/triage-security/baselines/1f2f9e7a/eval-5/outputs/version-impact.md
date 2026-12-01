# Step 2 – Version Impact Analysis: TC-8005 (CVE-2026-40215)

## 2.1 – Supportability matrix

Loaded from the local `security-matrix.md` files (mock: `security-matrix-mock.md`).
Format validation passed: Supportability Matrix, Ecosystem Mappings, Source Pinning
Method, and Forward Pointer sections are all present, and the Ecosystem Mappings
columns match the template.

| Stream | Versions | Konflux repo |
|---|---|---|
| 2.1.x | 2.1.0 (`v0.3.8`), 2.1.1 (`v0.3.12`) | rhtpa-release.0.3.z |
| 2.2.x | 2.2.0 (`v0.4.5`), 2.2.1 (`v0.4.8`), 2.2.2 (retag of 2.2.1, `v0.4.8`), 2.2.3 (`v0.4.11`), 2.2.4 (`v0.4.12`) | rhtpa-release.0.4.z |

## 2.2 – Development stream

Jira was not queried (eval constraint), so no unreleased `RHTPA` versions could be
discovered and no development-stream HEAD row is included. 2.2.x is the latest
configured stream (no forward pointer). The engineer should confirm whether an
unreleased version (for example RHTPA 2.2.5 or 3.0) exists and check
`git show HEAD:rpms.lock.yaml` on its branch.

## 2.3 – Dependency extraction (rpms.lock.yaml at pinned tags)

Command per tag: `git show <tag>:rpms.lock.yaml | grep 'openssl-libs'`. Output was
simulated from the mock lock-file data. Every stream is checked, not only the scoped one.

Comparison is RPM EVR against the fix threshold `3.0.7-28.el9_4`. The version is the
same (3.0.7) in every row, so the release number decides the result.

## 2.4 – Version Impact table

```
Version Impact for CVE-2026-40215 (openssl-libs < 3.0.7-28.el9_4):
```

| Version | Stream | Tag | openssl-libs (rpms.lock.yaml) | Affected? | Notes |
|---------|--------|-----|-------------------------------|-----------|-------|
| 2.1.0 | 2.1.x | `v0.3.8` | 3.0.7-24.el9 | YES | Outside issue scope (cross-stream) |
| 2.1.1 | 2.1.x | `v0.3.12` | 3.0.7-24.el9 | YES | Outside issue scope (cross-stream) |
| **2.2.0** | 2.2.x | `v0.4.5` | 3.0.7-25.el9_3 | **YES** | In scope |
| **2.2.1** | 2.2.x | `v0.4.8` | 3.0.7-27.el9_4 | **YES** | In scope |
| **2.2.2** | 2.2.x | `v0.4.8` | — | **YES** | Same as 2.2.1 (backend retag; lock check skipped, result carried forward) |
| 2.2.3 | 2.2.x | `v0.4.11` | 3.0.7-28.el9_4 | NO | Ships fixed version |
| 2.2.4 | 2.2.x | `v0.4.12` | 3.0.7-28.el9_4 | NO | Ships fixed version |
| dev (unknown) | — | HEAD | not checked | — | Development stream not discoverable without Jira |

**In-scope (2.2.x) result:** 2.2.0, 2.2.1, and 2.2.2 are affected. 2.2.3 and 2.2.4
already ship the fixed `3.0.7-28.el9_4`. The fix first shipped in 2.2.3.

**Cross-stream result:** 2.1.0 and 2.1.1 (stream 2.1.x) are also affected. This feeds
Case A in Step 8.

## 2.3.5 – Dependency chain context

```
Dependency chain for openssl-libs (RPM), stream 2.2.x:
  rpms.lock.yaml: present at v0.4.5 (3.0.7-25.el9_3), v0.4.8 (3.0.7-27.el9_4),
                  v0.4.11 / v0.4.12 (3.0.7-28.el9_4) → explicit install
  SBOM verification: ⚠️ skipped — cosign not available (external tools not permitted in this run;
                     final-image / base-image SBOM comparison not performed).
                     Using rpms.lock.yaml classification only.
  Origin: explicit install (openssl-libs resolved via rpms.in.yaml / rpms.lock.yaml in the Konflux release repo)

Remediation: update the package spec in rpms.in.yaml / rpms.lock.yaml (regenerate the lock)
so openssl-libs >= 3.0.7-28.el9_4. Already true at v0.4.11 and later.
```

```
Dependency chain for openssl-libs (RPM), stream 2.1.x (cross-stream context):
  rpms.lock.yaml: present at v0.3.8 / v0.3.12 (3.0.7-24.el9) → explicit install
  SBOM verification: ⚠️ skipped — cosign not available. Using rpms.lock.yaml classification only.
  Origin: explicit install
```

- Base image reference: not needed because the origin is explicit install. The
  Dockerfile was not inspected (no `git show` in this run).
- Introduction point: openssl-libs is in `rpms.lock.yaml` at every pinned tag in both
  streams, so the origin does not change across versions. The version moves from
  `-24.el9` (2.1.x) to `-25.el9_3` (2.2.0), then `-27.el9_4` (2.2.1), then `-28.el9_4` (2.2.3+).

## 2.5 – Upstream fix status

The RPM Ecosystem Mappings row has no Upstream Branch (`—`), so the upstream source
branch check does not apply. The fix lives in the Konflux release repo.

| Stream | Ecosystem | Upstream Branch | Version at latest release | Fixed? |
|--------|-----------|-----------------|---------------------------|--------|
| 2.2.x | RPM | — (Konflux repo) | 3.0.7-28.el9_4 (2.2.4 / `v0.4.12`) | YES (latest release) |
| 2.1.x | RPM | — (Konflux repo) | 3.0.7-24.el9 (2.1.1 / `v0.3.12`) | NO |

Next step: the engineer reviews and confirms this table before Step 3.
