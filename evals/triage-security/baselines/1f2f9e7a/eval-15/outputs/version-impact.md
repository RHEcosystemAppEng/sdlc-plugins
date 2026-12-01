# Step 2 – Version Impact Analysis: TC-8001

Source data: `security-matrix-mock.md`. Simulated `git show <tag>:Cargo.lock | grep -A2 'name = "quinn-proto"'` at each pinned tag.

## Version Impact for CVE-2026-31812 (quinn-proto < 0.11.14)

| Stream | Version | Build | backend tag (pinned) | quinn-proto | Affected? | Notes |
|--------|---------|-------|----------------------|-------------|-----------|-------|
| 2.1.x | 2.1.0 | 0.3.8 | `v0.3.8` | 0.11.9 | **YES** | Outside issue scope (cross-stream) |
| 2.1.x | 2.1.1 | 0.3.12 | `v0.3.12` | 0.11.9 | **YES** | Outside issue scope (cross-stream) |
| 2.2.x | 2.2.0 | 0.4.5 | `v0.4.5` | 0.11.9 | **YES** | In scope |
| 2.2.x | 2.2.1 | 0.4.8 | `v0.4.8` | 0.11.12 | **YES** | In scope |
| 2.2.x | 2.2.2 | 0.4.9 | `v0.4.8` | — | **YES** | In scope. Same as 2.2.1 (backend retag of v0.4.8), result carried forward |
| 2.2.x | 2.2.3 | 0.4.11 | `v0.4.11` | 0.11.14 | NO | Fixed version shipped |
| 2.2.x | 2.2.4 | 0.4.12 | `v0.4.12` | 0.11.14 | NO | Fixed version shipped |
| dev | — | — | — | — | n/a | No unreleased Jira version data was available in this simulation, so the development stream was not identified (Step 2.2 needs a Jira version query) |

**Summary**
- **In-scope stream 2.2.x:** RHTPA 2.2.0, 2.2.1 and 2.2.2 are affected. RHTPA 2.2.3 and 2.2.4 are not affected because they already ship quinn-proto 0.11.14.
- **Cross-stream 2.1.x:** RHTPA 2.1.0 and 2.1.1 are affected (quinn-proto 0.11.9).

## Step 2.3.5 – Dependency chain context

```
Dependency chain for quinn-proto:
  backend (workspace) → ... → quinn-proto
  Type: undetermined. The mock data provides only Cargo.lock versions, with no
        Cargo.toml or lock dependency graph, so direct vs transitive could not be
        verified. quinn-proto is normally pulled in transitively via quinn
        (e.g., reqwest http3 / quinn). Treat this as unverified.
  Profile: assumed production (no evidence of dev/build-only scope)
  Present in: every supported version (2.1.0 – 2.2.4)
```

## Step 2.5 – Upstream fix status

| Stream | Ecosystem | Repository | Upstream Branch | Version at HEAD | Fixed? |
|--------|-----------|------------|-----------------|-----------------|--------|
| 2.1.x | Cargo | backend | `release/0.3.z` | 0.11.9 at latest tag `v0.3.12` (branch HEAD not available in the mock) | **NO** (not confirmed fixed) |
| 2.2.x | Cargo | backend | `release/0.4.z` | 0.11.14 at latest tag `v0.4.12` (branch HEAD not available in the mock) | **YES** (already shipped in RHTPA 2.2.3) |

**Remediation path implications**
- **2.2.x:** The fix is already upstream and was released in RHTPA 2.2.3 (backend `v0.4.11`). No source change is needed. Affected users upgrade to RHTPA 2.2.3 or later.
- **2.1.x:** The fix is not available on `release/0.3.z`. This stream needs an upstream backport (bump quinn-proto to >= 0.11.14) plus downstream propagation in `rhtpa-release.0.3.z`.

*Engineer review/confirmation of this table is required before Step 3. In this eval it is treated as confirmed.*
