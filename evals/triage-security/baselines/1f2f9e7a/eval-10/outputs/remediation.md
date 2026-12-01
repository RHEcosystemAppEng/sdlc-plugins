# Step 8 – Remediation: TC-8020 (CVE-2026-55123, tokio < 1.42.0)

## Decision

- Supported versions affected: YES. Case C does not apply.
- The issue is scoped (`[rhtpa-2.2]`) and another stream (rhtpa-2.1) is affected, so **Case A** applies: a cross-stream comment plus preemptive tasks for rhtpa-2.1, which has no CVE Jira.
- The issue's own stream is affected, so **Case B** applies: standard remediation tasks for rhtpa-2.2.
- Ecosystem Cargo means a source dependency. Upstream fix not confirmed, so we create 2 tasks per stream (upstream backport + downstream propagation).
- Total: **4 tasks**. 2 are standard (2.2.x) and 2 are preemptive (2.1.x).
- Security level: copy TC-8020's `security` level onto every created task (the mock shows none; omit only if the parent has none).
- After each task is created, a description digest comment (`[sdlc-workflow] Description digest: <sha256-...>`) is posted **before** any link or other comment.

---

## Case B – Standard remediation tasks for stream rhtpa-2.2 (2.2.x)

### Task B1 – Upstream backport (2.2.x)

- **Summary:** Remediate CVE-2026-55123: bump tokio to 1.42.0 (rhtpa-2.2)
- **Type:** Task, project TC
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-55123`
- **Links:** TC-8020 -> B1 **Depend**. B1 **Blocks** B2. B1 **Blocks** the RHTPA 2.2.x release Task (if Step 7.5 is active).

```
## Repository

backend (rhtpa-backend)

## Target Branch

release/0.4.z

## Description

Remediate CVE-2026-55123: tokio use-after-free when a spawned task is aborted while
holding a borrowed reference (memory corruption / potential code execution).
The vulnerable dependency (tokio < 1.42.0) must be updated to the fixed version (1.42.0+).

Affected versions: RHTPA 2.2.0 (tokio 1.41.1), RHTPA 2.2.1 (tokio 1.41.1), RHTPA 2.2.2 (retag of 2.2.1)
Source commit(s): v0.4.5, v0.4.8

Upstream fix: https://github.com/tokio-rs/tokio/pull/7001
Advisory: https://github.com/advisories/GHSA-2026-tk91-v5pp

## Implementation Notes

- Target branch: release/0.4.z
- **Dependency type**: direct (to be confirmed in Cargo.toml; if transitive, use the two-tier approach below)

### Remediation approach (direct dependency)

- Update tokio dependency to >= 1.42.0 in Cargo.lock (`cargo update -p tokio` or bump in Cargo.toml)
- If a direct bump introduces breaking changes, assess whether a code-level workaround is viable (see upstream changelog)

### Remediation approach (transitive dependency)

**Preferred: bump the direct dependency** that pulls in tokio to a version whose transitive closure includes tokio >= 1.42.0.
**Fallback: pin the transitive dependency directly** — `cargo add tokio@1.42.0`; document why the direct bump was not viable in the PR description.

### Coordination Guidance

This component is public upstream. Coordinate fix with upstream maintainers if the vulnerability is not yet public. Follow your organization's embargo policy before discussing in public channels or PRs.

## Acceptance Criteria

- [ ] tokio dependency is >= 1.42.0
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency

## Dependencies

- Depends on: TC-8020 (parent tracking issue)
```

### Task B2 – Downstream propagation (2.2.x)

- **Summary:** Propagate CVE-2026-55123 fix: update rhtpa-backend ref in rhtpa-release.0.4.z (rhtpa-2.2)
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-55123`
- **Links:** TC-8020 -> B2 **Depend**. Blocked by B1. B2 **Blocks** the RHTPA 2.2.x release Task (if active).

```
## Repository

rhtpa-release.0.4.z

## Target Branch

main

## Description

Update rhtpa-backend reference in rhtpa-release.0.4.z to pick up the
CVE-2026-55123 fix from <B1-key>.

The upstream backport (<B1-key>) bumps tokio to 1.42.0 on release/0.4.z. Once that
PR merges, update the source pinning in this Konflux release repo so the next build
ships the fix.

## Implementation Notes

- Source pinning method: artifacts.lock.yaml (download URL contains tag, e.g., v0.4.12)
- **Dependency type**: direct — carried forward from upstream task
- Update the rhtpa-backend reference to the merged commit or new release tag
- If the upstream fix pinned a transitive dependency directly, verify the pinning is reflected in the downstream build's lock file
- Verify the Konflux build pipeline triggers successfully

### Coordination Guidance

This component is public upstream. Coordinate fix with upstream maintainers if the vulnerability is not yet public. Follow your organization's embargo policy before discussing in public channels or PRs.

## Acceptance Criteria

- [ ] rhtpa-backend reference updated to include the fix
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <B1-key> (upstream backport must merge first)
- Depends on: TC-8020 (parent tracking issue)
```

---

## Case A – Preemptive tasks for stream rhtpa-2.1 (2.1.x, no CVE Jira)

The Step 4 JQL found no CVE-2026-55123 Vulnerability issue for rhtpa-2.1, so we create preemptive tasks. They differ from standard tasks in four ways:
- They carry the extra label `security-preemptive`.
- The link to TC-8020 is **Related**, not Depend.
- The description starts with the preemptive prefix.
- They are not linked to release Jira.

### Task A1 – Upstream backport (2.1.x, preemptive)

- **Summary:** Remediate CVE-2026-55123: bump tokio to 1.42.0 (rhtpa-2.1)
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-55123`, `security-preemptive`
- **Links:** TC-8020 -> A1 **Related**. A1 **Blocks** A2.

```
## Repository

backend (rhtpa-backend)

## Target Branch

release/0.3.z

## Description

> **Preemptive remediation**: This task was created proactively from cross-stream
> impact analysis of TC-8020 (stream rhtpa-2.2).
> No stream-specific CVE Jira exists yet for this stream. When PSIRT creates one,
> this task will be linked and the `security-preemptive` label removed.

Remediate CVE-2026-55123: tokio use-after-free when a spawned task is aborted while
holding a borrowed reference. The vulnerable dependency (tokio < 1.42.0) must be
updated to the fixed version (1.42.0+).

Affected versions: RHTPA 2.1.0 (tokio 1.40.0), RHTPA 2.1.1 (tokio 1.40.0)
Source commit(s): v0.3.8, v0.3.12

Upstream fix: https://github.com/tokio-rs/tokio/pull/7001
Advisory: https://github.com/advisories/GHSA-2026-tk91-v5pp

## Implementation Notes

- Target branch: release/0.3.z
- **Dependency type**: direct (to be confirmed in Cargo.toml; if transitive, use the two-tier approach below)
- Note: 1.40.0 -> 1.42.0 crosses two minor versions; check the tokio changelog for MSRV/behavior changes on this older branch.

### Remediation approach (direct dependency)

- Update tokio dependency to >= 1.42.0 in Cargo.lock
- If a direct bump introduces breaking changes, assess whether a code-level workaround is viable

### Remediation approach (transitive dependency)

**Preferred:** bump the direct dependency that pulls in tokio. **Fallback:** `cargo add tokio@1.42.0`; document why in the PR.

### Coordination Guidance

This component is public upstream. Coordinate fix with upstream maintainers if the vulnerability is not yet public. Follow your organization's embargo policy before discussing in public channels or PRs.

## Acceptance Criteria

- [ ] tokio dependency is >= 1.42.0
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency

## Dependencies

- Related to: TC-8020 (originating CVE Jira, stream rhtpa-2.2)
```

### Task A2 – Downstream propagation (2.1.x, preemptive)

- **Summary:** Propagate CVE-2026-55123 fix: update rhtpa-backend ref in rhtpa-release.0.3.z (rhtpa-2.1)
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-55123`, `security-preemptive`
- **Links:** TC-8020 -> A2 **Related**. Blocked by A1.

```
## Repository

rhtpa-release.0.3.z

## Target Branch

main

## Description

> **Preemptive remediation**: This task was created proactively from cross-stream
> impact analysis of TC-8020 (stream rhtpa-2.2).
> No stream-specific CVE Jira exists yet for this stream. When PSIRT creates one,
> this task will be linked and the `security-preemptive` label removed.

Update rhtpa-backend reference in rhtpa-release.0.3.z to pick up the
CVE-2026-55123 fix from <A1-key>.

The upstream backport (<A1-key>) bumps tokio to 1.42.0 on release/0.3.z. Once that
PR merges, update the source pinning in this Konflux release repo so the next build
ships the fix.

## Implementation Notes

- Source pinning method: artifacts.lock.yaml (download URL contains tag, e.g., v0.3.12)
- **Dependency type**: direct — carried forward from upstream task
- Update the rhtpa-backend reference to the merged commit or new release tag
- Verify the Konflux build pipeline triggers successfully

### Coordination Guidance

This component is public upstream. Coordinate fix with upstream maintainers if the vulnerability is not yet public. Follow your organization's embargo policy before discussing in public channels or PRs.

## Acceptance Criteria

- [ ] rhtpa-backend reference updated to include the fix
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <A1-key> (upstream backport must merge first)
- Related to: TC-8020 (originating CVE Jira, stream rhtpa-2.2)
```

---

## Link topology

| From (inward) | To (outward) | Type |
|---------------|--------------|------|
| TC-8020 | B1 | Depend |
| TC-8020 | B2 | Depend |
| B1 | B2 | Blocks |
| B1, B2 | RHTPA 2.2.x release Task (if Step 7.5 active) | Blocks |
| RHTPA 2.2.x release Task | TC-8020 | Related |
| TC-8020 | A1 | Related |
| TC-8020 | A2 | Related |
| A1 | A2 | Blocks |

## Pre-creation checklist

- [x] Task count per stream = 2 (Cargo is a source dependency) for both 2.2.x and 2.1.x
- [x] Cross-stream coverage: rhtpa-2.1 has preemptive tasks (no sibling CVE Jira exists)
- [x] Link types: Depend (own CVE), Related (preemptive to originating CVE), Blocks (upstream to downstream)
- [x] Preemptive labels: A1 and A2 carry `security-preemptive`
- [x] Coordination guidance: `upstream` (default, no Deployment Context column)
- [x] Release Jira linking: only non-preemptive tasks (B1, B2), if a release Task exists or is created
- [x] Dedup consistency: 7.5.3 skipped (field not configured), so no dedup'd streams

## Vulnerability transitions and labels (proposed, each needs confirmation)

- Transition TC-8020 -> In Progress (skip if already in an indeterminate status such as Assigned)
- Add label `ai-cve-triaged` to TC-8020
- Task-list comment on TC-8020: "Remediation tasks created: <B1-key> (upstream backport), <B2-key> (downstream propagation, blocked by <B1-key>)" + Comment Footnote
- Post-triage summary comment (version impact table, Affects Versions correction, outcome, the 4 task keys, release Jira refs, no dedup, @mention of the TC-8020 reporter, Comment Footnote "This comment was AI-generated by sdlc-workflow/triage-security v0.14.1.")
