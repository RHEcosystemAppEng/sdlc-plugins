# Step 2 – Version Impact Analysis: TC-8051

## 2.1 – Supportability matrix (aggregated)

| Stream | Version | backend tag | Notes |
|--------|---------|-------------|-------|
| 2.1.x | 2.1.0 | v0.3.8 | |
| 2.1.x | 2.1.1 | v0.3.12 | |
| 2.2.x | 2.2.0 | v0.4.5 | |
| 2.2.x | 2.2.1 | v0.4.8 | |
| 2.2.x | 2.2.2 | v0.4.8 | backend retag of 2.2.1 |
| 2.2.x | 2.2.3 | v0.4.11 | |
| 2.2.x | 2.2.4 | v0.4.12 | |

Both matrix sections passed format validation: all required sections are present and the Ecosystem Mappings columns match the template.

## 2.2 – Development stream

Not determined. Finding the development stream needs Jira unreleased-version metadata (`getJiraIssueTypeMetaWithFields`), and the fixture provides neither that nor branch-HEAD lock data. No dev-stream row is shown because the skill does not allow fabricated data. **The engineer needs to confirm whether a development stream exists and supply its HEAD lock data.**

## 2.3 – Version Impact Table

Method: Cargo, `git show <tag>:Cargo.lock | grep -A2 'name = "rustls"'` at each pinned tag (simulated with the fixture's lock data). Fix threshold: rustls < 0.23.5 (from the Jira description; Step 1.5 external sources were unavailable).

```
Version Impact for CVE-2026-99002 (rustls < 0.23.5):
Issue stream scope: 2.2.x
```

| Version | Stream | rustls | In affected range? | Shipped in default build? | Affected? | Notes |
|---------|--------|--------|--------------------|---------------------------|-----------|-------|
| 2.1.0 | 2.1.x | — (not present) | NO | NO | NO | not in Cargo.lock (only native-tls available); outside issue scope |
| 2.1.1 | 2.1.x | — (not present) | NO | NO | NO | not in Cargo.lock; outside issue scope |
| 2.2.0 | 2.2.x | 0.23.4 | YES | NO (feature-gated) | YES (lock file), feature-gated | in scope; `tls-rustls` is a non-default feature |
| 2.2.1 | 2.2.x | 0.23.4 | YES | NO (feature-gated) | YES (lock file), feature-gated | in scope |
| 2.2.2 | 2.2.x | — | YES | NO (feature-gated) | YES (lock file), feature-gated | same as 2.2.1 (backend retag of v0.4.8) |
| 2.2.3 | 2.2.x | 0.23.4 | YES | NO (feature-gated) | YES (lock file), feature-gated | in scope |
| 2.2.4 | 2.2.x | 0.23.4 | YES | NO (feature-gated) | YES (lock file), feature-gated | in scope |
| dev | — | unknown | — | — | UNKNOWN | no dev-stream evidence provided; engineer must confirm |

**Reading the table:** Cargo.lock records optional dependencies even when the feature that enables them is off. So rustls 0.23.4, which is inside the affected range, appears in the lock file for every 2.2.x release. The product's default feature set is `["tls-native"]`, though, so the rustls code is not compiled into or run by the default shipped build. Strictly, the lock file shows every 2.2.x version as within the vulnerable range. The feature gate is a mitigating factor that needs the engineer's decision (see `feature-gate-prompt.md`).

**Cross-stream impact:** none. The 2.1.x stream does not contain rustls, so Case A (cross-stream preemptive remediation) does not apply.

## 2.3.5 – Dependency Chain Context

```
Dependency chain for rustls:
  backend (workspace) → rustls
  Type: direct dependency (optional)
  Profile: feature-gated. Declared with `optional = true` behind the
           NON-DEFAULT feature "tls-rustls"
  Default features: ["tls-native"]. Default features do NOT include
           "tls-rustls". The product ships with "tls-native"
           (native-tls) enabled by default, so rustls is not compiled
           into the default production build.

Feature declaration (backend/Cargo.toml, v0.4.5+):
  [dependencies]
  rustls = { version = "0.23.4", optional = true }

  [features]
  default    = ["tls-native"]
  tls-native = ["dep:native-tls"]
  tls-rustls = ["dep:rustls"]

First appeared: 2.2.0 (backend v0.4.5; added as an alternative TLS backend)
Not present in: 2.1.x (only native-tls was available)

Remediation (only if the engineer chooses to remediate despite the gate):
  direct dependency, so bump rustls to >= 0.23.5 in backend/Cargo.toml
  (`rustls = { version = "0.23.5", optional = true }`) and refresh Cargo.lock.
```

**Dependency scope decision:** this matches the **feature-gated optional dependency** branch of the decision tree. It is not dev-only or build-only, so the `dev-dependency` label and Normal-priority override do not apply. Before any remediation tasks are created, the engineer must answer the VEX justification prompt ("Vulnerable Code not in Execute Path"). See `feature-gate-prompt.md`.

## 2.5 – Upstream Fix Status

| Stream | Ecosystem | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|-----------------|-----------------|--------|
| 2.2.x | Cargo | release/0.4.z | unknown (no branch-HEAD lock data in fixture) | UNKNOWN |

The fixture has no HEAD data for `release/0.4.z`, so upstream fix status cannot be determined and has not been invented. If the engineer chooses remediation (option 2), they must confirm whether `release/0.4.z` already ships rustls >= 0.23.5. That decides between the "dependency bump + downstream propagation" task pair and the "upstream backport + downstream propagation" pair.

## Implications for later steps (pending engineer confirmation)

- **Step 3 (Affects Versions):** the PSIRT value is `RHTPA 2.2.0`. The lock file shows 2.2.0–2.2.4 all contain rustls 0.23.4. If the engineer proceeds with remediation, the proposed correction is RHTPA 2.2.0, 2.2.1, 2.2.2, 2.2.3, 2.2.4. If the engineer applies the VEX justification, the issue is closed as not affected and no Affects Versions expansion is needed.
- **Step 8:** the outcome depends on the feature-gate prompt. Option 1 is Case C: close as Not a Bug with VEX `customfield_12345` = "Vulnerable Code not in Execute Path". Option 2 is Case B: 2 Cargo remediation tasks for the 2.2.x stream.

Waiting for the engineer to review and confirm this table before Step 3.
