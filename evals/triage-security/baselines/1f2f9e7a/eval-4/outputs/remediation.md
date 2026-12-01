# TC-8004 — Steps 7, 7.5, 8: Remediation

## Step 7 – Concurrent triage detection

Skipped because the Upstream Affected Component custom field is not configured.

## Step 7.5 – Release Jira orchestration (2.1.x only)

The only affected stream is **2.1.x**. Release Jira is resolved only for this stream. No release
Jira is created or searched for 2.2.x because it is not affected.

- 7.5.1: Find or create the Epic `"RHTPA <next 2.1.z version> Release Tasks"`. The target version
  (for example 2.1.2) is not in the eval data and must be confirmed by the engineer before an Epic
  is created (individual confirmation).
- 7.5.2: Find or create the Task `"RHTPA <version> CVE triage"` as a child of that Epic (individual
  confirmation).
- 7.5.3: Cross-CVE dedup check. The Upstream Affected Component field is not configured, so no
  existing remediation task match is possible. The 2.1.x stream is **not dedup'd**.

The release Epic and Task are referred to below as `<release-task-2.1>`.

## Step 8 – Decision

- Supported versions are affected: yes (2.1.0, 2.1.1).
- The issue is unscoped, so **Case A is skipped**. There is no cross-stream comment and no
  preemptive tasks.
- **Case B**: create remediation tasks **only for the affected stream, 2.1.x**.
- **No tasks for 2.2.x.** Every 2.2.x version (2.2.0–2.2.4) already ships h2 >= 0.4.8.
- Ecosystem is Cargo (source dependency), so 2 tasks for 2.1.x. Step 2.5 did not confirm a fix on
  `release/0.3.z`, so the pair is upstream backport plus downstream propagation.
- Case C (close as Not a Bug) does not apply. The VEX field is not set.

### Pre-creation checklist

- [x] Task count per stream: 2.1.x has 2 tasks (Cargo source dependency). 2.2.x has 0 tasks (not affected).
- [x] Cross-stream coverage: not applicable (unscoped issue).
- [x] Link types: Depend (TC-8004 → each task), Blocks (upstream task → downstream task), Blocks (tasks → release Task), Related (release Task ↔ TC-8004).
- [x] Preemptive labels: none (no preemptive tasks).
- [x] Coordination guidance: omitted (Source Repositories table has no Deployment Context column).
- [x] Release Jira linking: both 2.1.x tasks block `<release-task-2.1>`, and TC-8004 is Related to it.
- [x] Dedup consistency: no dedup'd streams.

---

## Task 1 (2.1.x) — Upstream backport

- **Summary:** `Remediate CVE-2026-33501: bump h2 to 0.4.8 (2.1.x)`
- **Issue type:** Task, project TC
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-33501`
- **Security level:** copied from TC-8004 (if set)
- **Priority:** inherits the CVE priority (production dependency, not dev-only)

```
## Repository

backend (rhtpa-backend)

## Target Branch

release/0.3.z

## Description

Remediate CVE-2026-33501: h2 memory exhaustion via unbounded accumulation of
CONTINUATION frames following a HEADERS frame.
The vulnerable dependency (h2 < 0.4.8) must be updated to the fixed version (0.4.8+).

Affected versions: RHTPA 2.1.0, RHTPA 2.1.1 (both ship h2 0.4.5)
Source commit(s): backend v0.3.8 (2.1.0), backend v0.3.12 (2.1.1)

Upstream fix: https://github.com/hyperium/h2/pull/812
Advisory: https://github.com/advisories/GHSA-2026-kv8p-r3n7

## Implementation Notes

- Target branch: release/0.3.z
- **Dependency type**: to be confirmed — h2 is typically transitive
  (chain: backend → reqwest/axum/tonic → hyper → h2). Verify with `cargo tree -i h2`.
- Not identified as dev-only or build-only; standard priority applies.

### Remediation approach (transitive dependency)

**Preferred: bump the direct dependency**
- Identify the direct dependency that pulls in h2 (e.g., hyper / reqwest)
- Bump it (or run `cargo update -p h2` if semver-compatible) so the resolved
  h2 is >= 0.4.8
- Verify the bump does not introduce breaking API changes

**Fallback: pin the transitive dependency directly**
- `cargo add h2@0.4.8` to override the transitive resolution
- Document why the direct dependency bump was not viable in the PR description

### Remediation approach (direct dependency)

If h2 turns out to be a direct dependency of a workspace member:
- Update h2 to >= 0.4.8 in Cargo.toml / Cargo.lock

## Acceptance Criteria

- [ ] h2 dependency is >= 0.4.8 in Cargo.lock on release/0.3.z
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency

## Dependencies

- Depends on: TC-8004 (parent tracking issue)
```

## Task 2 (2.1.x) — Downstream propagation

- **Summary:** `Propagate CVE-2026-33501 fix: update backend ref in rhtpa-release.0.3.z (2.1.x)`
- **Issue type:** Task, project TC
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-33501`
- **Security level:** copied from TC-8004 (if set)

```
## Repository

rhtpa-release.0.3.z

## Target Branch

main

## Description

Update backend reference in rhtpa-release.0.3.z to pick up the
CVE-2026-33501 fix from <upstream-task-key>.

The upstream backport (<upstream-task-key>) bumps h2 to 0.4.8 on
release/0.3.z. Once that PR merges, update the source pinning in this
Konflux release repo so the next 2.1.x build ships the fix.

## Implementation Notes

- Source pinning method: artifacts.lock.yaml (download URL contains tag, e.g., v0.3.12)
- **Dependency type**: carried forward from <upstream-task-key>
- Update the backend reference to the merged commit or new release tag (after v0.3.12)
- If the upstream fix pinned h2 directly (fallback approach), verify the
  pinning is reflected in the downstream build's lock file
- Verify the Konflux build pipeline triggers successfully

## Acceptance Criteria

- [ ] backend reference updated to include the fix
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <upstream-task-key> (upstream backport must merge first)
- Depends on: TC-8004 (parent tracking issue)
```

---

## Ordered Jira operations (all require engineer confirmation; none executed)

1. Create Task 1 and post the description digest comment (`[sdlc-workflow] Description digest: sha256-...`).
2. Create Task 2 and post its description digest comment.
3. Link TC-8004 → Task 1 (Depend). Link TC-8004 → Task 2 (Depend).
4. Link Task 1 → Task 2 (Blocks).
5. Link Task 1 and Task 2 → `<release-task-2.1>` (Blocks). Link `<release-task-2.1>` ↔ TC-8004 (Related).
6. Transition TC-8004 to In Progress, or skip if already Assigned or later. Assign it to the current user if not already assigned.
7. Comment on TC-8004: "Remediation tasks created: <task-1> (upstream backport), <task-2> (downstream propagation, blocked by <task-1>)", with the footnote.

## Post-triage summary

- Add the label `ai-cve-triaged` to TC-8004.
- Post a summary comment covering: the version impact table (2.1.x affected, 2.2.x not affected);
  the Affects Versions correction [RHTPA 2.1.0, RHTPA 2.2.0] → [RHTPA 2.1.0, RHTPA 2.1.1]; outcome
  "remediation created for 2.1.x only"; the two task keys; the release Epic and Task keys; dedup
  "none"; an @mention of the TC-8004 reporter (ADF mention node with the reporter account ID); and
  the Comment Footnote:

```
---
This comment was AI-generated by [sdlc-workflow/triage-security](https://github.com/RHEcosystemAppEng/sdlc-plugins) v0.14.1.
```

## Open items for the engineer

- The matrix is 156 days stale. Refresh it to confirm there are no newer 2.1.x or 2.2.x releases.
- Confirm the h2 version at `release/0.3.z` HEAD. If it is already >= 0.4.8, switch Task 1 to the
  dependency-bump variant (`cargo update -p h2`).
- Confirm 2.1.x lifecycle status (Step 5) and the target 2.1.z release version (Step 7.5).
- The due date (2026-08-01) has already passed.
