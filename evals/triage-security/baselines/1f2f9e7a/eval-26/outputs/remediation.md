# TC-8050 — Step 8: Remediation

## Decision

| Question | Answer |
|---|---|
| Any supported versions affected? | YES. criterion 0.5.1 (< 0.5.2) is in every 2.1.x and 2.2.x release. |
| Issue scoped? | YES, to 2.2.x (`[rhtpa-2.2]`). |
| Other streams affected? | YES, 2.1.x (2.1.0 and 2.1.1). |
| Outcome | **Case A** (cross-stream comment plus preemptive tasks for 2.1.x if it has no CVE Jira) **and Case B** (remediation tasks for 2.2.x). |
| Ecosystem category | Cargo, a source dependency. **Two tasks per stream**: upstream backport and downstream propagation. Step 2.5 did not confirm an upstream fix, so the bump variant is not used. |
| Dependency scope | **Dev-only** (`[dev-dependencies]`, not shipped in production). |
| Scope overrides applied to EVERY task | Label **`dev-dependency`** added. Priority **Normal**, overriding the CVE severity: it does not inherit CVSS 5.3 Medium or the PSIRT priority. A dev/build-only note is included in each description. |
| Close as Not a Bug? | **No.** Dev-only dependencies still carry supply chain risk, so the skill creates remediation rather than closing with VEX. |

---

## Case B — 2.2.x remediation tasks (linked to TC-8050 with "Depend")

### Task 1 — Upstream backport (2.2.x)

- **Summary**: Remediate CVE-2026-99001: bump criterion to 0.5.2 (2.2.x)
- **Issue type**: Task
- **Project**: TC
- **Labels**: `ai-generated-jira`, `Security`, `CVE-2026-99001`, **`dev-dependency`**
- **Priority**: **Normal** (dev-only dependency override; the CVE severity is not inherited)
- **Security level**: copied from TC-8050's `security` field (omitted if null)
- **Links**: TC-8050 → this task (Depend). This task Blocks Task 2. This task Blocks the 2.2.x release Task (if Step 7.5 is active).

```
## Repository

rhtpa-backend

## Target Branch

release/0.4.z

## Description

Remediate CVE-2026-99001: criterion path traversal in benchmark output — crafted
benchmark names containing path separators allow benchmark output files to be
written to arbitrary paths. The vulnerable dependency (criterion < 0.5.2) must be
updated to the fixed version (0.5.2+).

This dependency is dev/build-only and is not shipped in production. Remediation
priority is Normal (supply chain risk only).

Affected versions: RHTPA 2.2.0, 2.2.1, 2.2.2 (retag of 2.2.1), 2.2.3, 2.2.4
Source commit(s): v0.4.5, v0.4.8, v0.4.11, v0.4.12

Upstream fix: none listed in remote links
Advisory: https://www.cve.org/CVERecord?id=CVE-2026-99001

## Implementation Notes

- Target branch: release/0.4.z
- **Dependency type**: direct (chain: backend (workspace) → criterion; declared in
  `[dev-dependencies]` of backend/Cargo.toml, used for benchmarks only)
- **Dependency scope**: dev-only — criterion is NOT compiled into the production
  binary or container image. Per Step 2.3.5, remediation priority is Normal
  regardless of CVE severity; the `dev-dependency` label is applied to this task.

### Remediation approach (direct dependency)

- Update criterion to >= 0.5.2 in backend/Cargo.toml `[dev-dependencies]`
  (currently `criterion = "0.5.1"`) and refresh Cargo.lock
  (e.g. `cargo update -p criterion`)
- If the bump introduces breaking changes to benchmark code, assess the
  upstream criterion changelog and adapt benches accordingly

## Acceptance Criteria

- [ ] criterion dependency is >= 0.5.2
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency
- [ ] Benchmarks compile (`cargo bench --no-run`)

## Dependencies

- Depends on: TC-8050 (parent tracking issue)
```

Post-creation: post the description digest comment `[sdlc-workflow] Description digest: <sha256-md:...>` before any links or other comments.

### Task 2 — Downstream propagation (2.2.x)

- **Summary**: Propagate CVE-2026-99001 fix: update rhtpa-backend ref in rhtpa-release.0.4.z (2.2.x)
- **Issue type**: Task
- **Project**: TC
- **Labels**: `ai-generated-jira`, `Security`, `CVE-2026-99001`, **`dev-dependency`**
- **Priority**: **Normal** (dev-only dependency override)
- **Security level**: copied from TC-8050
- **Links**: TC-8050 → this task (Depend). Task 1 Blocks this task. This task Blocks the 2.2.x release Task (if active).

```
## Repository

rhtpa-release.0.4.z

## Target Branch

main

## Description

Update rhtpa-backend reference in rhtpa-release.0.4.z to pick up the
CVE-2026-99001 fix from <Task 1 key>.

The upstream backport (<Task 1 key>) bumps criterion to 0.5.2 on release/0.4.z.
Once that PR merges, update the source pinning in this Konflux release repo so
the next build ships the fix.

This dependency is dev/build-only and is not shipped in production. Remediation
priority is Normal (supply chain risk only).

## Implementation Notes

- Source pinning method: artifacts.lock.yaml (download URL contains tag, e.g. v0.4.12)
- **Dependency type**: direct (dev-only, `[dev-dependencies]`) — carried forward from upstream task
- Update the rhtpa-backend reference to the merged commit or new release tag
- Verify the Konflux build pipeline triggers successfully
- The production image is not expected to change in content for criterion
  (dev-only); this update keeps the pinned source tree free of the vulnerable
  version for supply-chain hygiene and scanner accuracy

## Acceptance Criteria

- [ ] rhtpa-backend reference updated to include the fix
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <Task 1 key> (upstream backport must merge first)
- Depends on: TC-8050 (parent tracking issue)
```

Post-creation: post the description digest comment before links.

---

## Case A — Cross-stream impact (2.1.x)

### Cross-stream comment on TC-8050 (proposed)

```
Cross-stream impact: criterion < 0.5.2 also affects stream(s) 2.1.x
(RHTPA 2.1.0, 2.1.1 — criterion 0.5.1, dev-only [dev-dependencies]) based on
lock file analysis. These streams are tracked by companion issues (see Related
links) or may require separate PSIRT triage.

---
_This comment was AI-generated by [sdlc-workflow/triage-security](https://github.com/mrizzi/sdlc-plugins) v<plugin-version>._
```

### Preemptive tasks for 2.1.x

These are created **only if** the Step 4 sibling search finds no `[rhtpa-2.1]` Vulnerability issue for CVE-2026-99001. If a sibling exists, skip them, because 2.1.x is triaged through its own issue.

They use the same templates as the 2.2.x tasks, with these differences:

| | Task 3 — Upstream backport (2.1.x) | Task 4 — Downstream propagation (2.1.x) |
|---|---|---|
| Summary | Remediate CVE-2026-99001: bump criterion to 0.5.2 (2.1.x) | Propagate CVE-2026-99001 fix: update rhtpa-backend ref in rhtpa-release.0.3.z (2.1.x) |
| Repository / branch | rhtpa-backend / `release/0.3.z` | rhtpa-release.0.3.z / `main` |
| Affected versions | RHTPA 2.1.0, 2.1.1 (tags v0.3.8, v0.3.12) | — |
| Labels | `ai-generated-jira`, `Security`, `CVE-2026-99001`, `security-preemptive`, **`dev-dependency`** | same |
| Priority | **Normal** (dev-only override) | **Normal** (dev-only override) |
| Link to TC-8050 | **Related** (not Depend) | **Related** |
| Other links | Blocks Task 4 | blocked by Task 3 |
| Release Jira | not linked (preemptive) | not linked (preemptive) |

Each description is prefixed with:

```
> **Preemptive remediation**: This task was created proactively from cross-stream
> impact analysis of TC-8050 (stream 2.2.x). No stream-specific CVE Jira exists yet
> for this stream. When PSIRT creates one, this task will be linked and the
> `security-preemptive` label removed.
```

Each description also includes the dev-only note: "This dependency is dev/build-only and is not shipped in production. Remediation priority is Normal (supply chain risk only)."

---

## Pre-creation checklist

- [x] Task count per stream: Cargo is a source dependency, so 2 tasks per stream (2.2.x: Tasks 1 and 2; 2.1.x: Tasks 3 and 4, preemptive).
- [x] Cross-stream coverage: 2.1.x gets preemptive tasks or is deferred to its sibling CVE Jira.
- [x] Link types: Depend (2.2.x tasks to TC-8050), Related (preemptive tasks to TC-8050), Blocks (upstream to downstream, and remediation to the release Task).
- [x] Preemptive labels: `security-preemptive` on the 2.1.x tasks only.
- [x] Dev-dependency handling: `dev-dependency` label and **Normal** priority on all tasks. The dev/build-only note is in each description.
- [x] Coordination guidance: omitted, because the Source Repositories table has no Deployment Context column.
- [x] Release Jira linking: 2.2.x Tasks 1 and 2 Block the 2.2.x release Task, and TC-8050 is Related to it (if Step 7.5 is active).
- [x] Dedup consistency: no dedup was applied, because the Upstream Affected Component field is not configured.

## Post-triage actions (proposed, each needs confirmation)

1. Transition TC-8050 to In Progress, unless it is already in Assigned or a later status.
2. Comment on TC-8050: "Remediation tasks created: <Task 1> (upstream backport), <Task 2> (downstream propagation, blocked by <Task 1>)". Add the preemptive task list comment if Tasks 3 and 4 are created. Both comments carry the Comment Footnote.
3. Add the `ai-cve-triaged` label to TC-8050.
4. Post a summary comment with the version impact table, the Affects Versions correction (adding 2.2.1–2.2.4), the outcome (remediation with dev-only Normal priority), task links, release Jira references, the dedup result (none), an ADF @mention of the TC-8050 reporter, and the Comment Footnote.
