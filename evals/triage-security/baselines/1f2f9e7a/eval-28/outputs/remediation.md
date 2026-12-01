# TC-8060 — Step 8: Remediation

## Decision

- Supported versions in scope (2.2.x) are affected: 2.2.0, 2.2.1, 2.2.2.
- The issue is scoped to `[rhtpa-2.2]`. No other stream is affected (2.1.x ships h2 0.4.5), so **Case A (cross-stream / preemptive) does not apply**.
- **Case B: create remediation tasks for stream 2.2.x.**
- Ecosystem is Cargo, a source dependency, so **2 tasks**: upstream fix in rhtpa-backend (`release/0.4.z`), then downstream propagation in rhtpa-release.0.4.z, which is blocked by the upstream task.
- Dependency type: **transitive (3 levels deep)**: `backend (workspace) → reqwest → hyper → h2`. Remediation follows the **two-tier approach**: bump the direct dependency first, and fall back to pinning h2 directly.
- Production-scope dependency. No `dev-dependency` label and no priority override.
- Coordination Guidance is omitted, because the Source Repositories table has no Deployment Context column (backward compatibility rule).
- Caveat for the engineer (see version-impact.md §2.5): 2.2.3 and 2.2.4 already ship h2 0.4.5. The fix is therefore probably already on `release/0.4.z`. Confirm with `git show` before creating Task 1. If it is confirmed, Task 1 becomes a verification/dependency-bump task, and Task 2 may reduce to confirming that the current reference (v0.4.11 or later) is shipped.

Pre-creation checklist:
- [x] Task count per stream: 2 (source dependency)
- [x] Cross-stream coverage: no other stream affected
- [x] Link types: Depend (TC-8060 → each task), Blocks (Task 1 → Task 2), Blocks (tasks → release Task), Related (release Task → TC-8060)
- [x] Preemptive labels: not applicable
- [x] Coordination guidance: omitted (no Deployment Context column)
- [x] Release Jira linking: pending Step 7.5 confirmation
- [x] Dedup consistency: Step 7.5.3 not applicable (Upstream Affected Component field not configured)

---

## Task 1 — Upstream fix (rhtpa-backend)

**Summary:** Remediate CVE-2026-99010: bump h2 to 0.4.5 (2.2.x)
**Labels:** `ai-generated-jira`, `Security`, `CVE-2026-99010`
**Security level:** copy from TC-8060 (`security` field). Omit only if TC-8060 has none.
**Priority / fixVersion:** prompt the engineer (CLAUDE.md: Prompt for priority / fixVersion = true)

```
## Repository

rhtpa-backend (backend)

## Target Branch

release/0.4.z

## Description

Remediate CVE-2026-99010: h2 memory exhaustion via CONTINUATION frames
(denial of service). The h2 crate does not limit the number of CONTINUATION
frames received for a single HEADERS frame, so a remote attacker can exhaust
server memory. The vulnerable dependency (h2 < 0.4.5) must be updated to
the fixed version (0.4.5+).

Affected versions: RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2 (2.2.2 is a backend
retag of 2.2.1)
Source commit(s): v0.4.5 (2.2.0), v0.4.8 (2.2.1 / 2.2.2)
Not affected: RHTPA 2.2.3 (v0.4.11) and RHTPA 2.2.4 (v0.4.12) already ship h2 0.4.5

Upstream fix: https://github.com/hyperium/h2/pull/800
Advisory: https://www.cve.org/CVERecord?id=CVE-2026-99010

## Implementation Notes

- Target branch: release/0.4.z
- **Dependency type**: transitive (chain: backend (workspace) → reqwest → hyper → h2)
  - Depth: 3 levels. h2 is NOT declared in backend/Cargo.toml.
  - Direct dependency: `reqwest = { version = "0.12", features = ["json"] }` in [dependencies]
  - Resolved in affected Cargo.lock: reqwest 0.12.5 → hyper 1.4.1 → h2 0.4.4
  - Profile: production (reqwest is a runtime dependency). This is not dev-only or
    build-only, so normal CVE priority applies.
  - Present since 2.1.0 (reqwest has always pulled in hyper/h2)
- First verify whether release/0.4.z HEAD already resolves h2 >= 0.4.5.
  The v0.4.11 and v0.4.12 tags ship h2 0.4.5. If HEAD is already fixed, record
  the fixing commit and close this task with that reference.

### Remediation approach (transitive dependency)

h2 is a transitive dependency pulled in through reqwest → hyper. Use a
two-tier approach:

**Preferred: bump the direct dependency**
- The direct dependency that pulls in h2 is reqwest (via hyper)
- Bump reqwest (and hyper, as resolved through it) to a version whose
  transitive closure includes h2 >= 0.4.5. Within the semver-compatible
  ranges, `cargo update -p reqwest -p hyper -p h2` may be sufficient.
- Verify the bump does not introduce breaking API changes to reqwest/hyper
- Confirm Cargo.lock resolves h2 >= 0.4.5 afterwards

**Fallback: pin the transitive dependency directly**
If bumping reqwest/hyper is not viable (breaking API changes, or no release
whose requirements allow the fixed h2):
- Cargo: `cargo add h2@0.4.5` to add h2 as a direct dependency, overriding
  the transitive resolution (or `cargo update -p h2 --precise 0.4.5` if the
  existing hyper requirement already permits 0.4.5)
- If hyper or reqwest pins h2 to a range excluding 0.4.5, coordinate with
  the intermediate package maintainers (hyperium/hyper, seanmonstar/reqwest)
  or use a higher hyper/reqwest version
- Document why the direct dependency bump was not viable in the PR description

## Acceptance Criteria

- [ ] h2 dependency is >= 0.4.5 in Cargo.lock on release/0.4.z
- [ ] Dependency chain backend → reqwest → hyper → h2 resolves to the fixed h2
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency

## Dependencies

- Depends on: TC-8060 (parent tracking issue)
```

---

## Task 2 — Downstream propagation (rhtpa-release.0.4.z)

**Summary:** Propagate CVE-2026-99010 fix: update rhtpa-backend ref in rhtpa-release.0.4.z (2.2.x)
**Labels:** `ai-generated-jira`, `Security`, `CVE-2026-99010`
**Security level:** copy from TC-8060

```
## Repository

rhtpa-release.0.4.z (git.example.com/rhtpa/rhtpa-release.0.4.z)

## Target Branch

main

## Description

Update rhtpa-backend reference in rhtpa-release.0.4.z to pick up the
CVE-2026-99010 fix from <Task 1 key>.

The upstream fix (<Task 1 key>) bumps h2 to 0.4.5 on release/0.4.z, using
the two-tier transitive approach (reqwest/hyper bump preferred, h2 pin as
fallback). Once that PR merges, update the source pinning in this Konflux
release repo so the next build ships the fix.

## Implementation Notes

- Source pinning method: artifacts.lock.yaml (download URL contains the backend
  tag, e.g., v0.4.12)
- **Dependency type**: transitive (chain: backend (workspace) → reqwest → hyper → h2),
  carried forward from the upstream task
- Update the rhtpa-backend reference to the merged commit or new release tag
- If the upstream fix pinned h2 directly (fallback approach), verify that the
  downstream build's Cargo.lock resolves h2 >= 0.4.5 after the reference update
- Note: the current 2.2.4 reference (v0.4.12) already ships h2 0.4.5. If no
  new upstream change is needed, confirm the shipped reference is v0.4.11 or later.
- Verify the Konflux build pipeline triggers successfully

## Acceptance Criteria

- [ ] rhtpa-backend reference updated to include the fix (h2 >= 0.4.5)
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <Task 1 key> (upstream fix must merge first)
- Depends on: TC-8060 (parent tracking issue)
```

---

## Proposed Jira operations (not executed; each needs confirmation)

1. Create Task 1. Post the description digest comment (`[sdlc-workflow] Description digest: sha256-md:<hex>`) before any links.
2. Create Task 2. Post its digest comment.
3. Links: TC-8060 → Task 1 (Depend), TC-8060 → Task 2 (Depend), Task 1 → Task 2 (Blocks).
4. Release Jira (Step 7.5, version to be confirmed): Task 1 and Task 2 → release Task (Blocks); release Task → TC-8060 (Related).
5. Affects Versions on TC-8060: RHTPA 2.2.0 → RHTPA 2.2.0, 2.2.1, 2.2.2.
6. Transition TC-8060 to In Progress if it is not already Assigned or later.
7. Add the `ai-cve-triaged` label.
8. Post a summary comment containing the impact table, the Affects Versions correction, the outcome (2 remediation tasks), the task keys, the release Jira keys, an @mention of the reporter (ADF mention, id `557058:psirt-analyst-mock-id`), and the triage-security comment footnote.
