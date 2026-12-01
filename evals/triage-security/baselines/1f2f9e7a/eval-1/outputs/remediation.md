# TC-8001 — Remediation Plan (Steps 4–8)

> Eval simulation. **No Jira operation has been performed.** Nothing has been searched,
> created, linked, labeled, transitioned, or commented on. Every item below is a proposal
> that waits for explicit engineer confirmation. Task keys appear as placeholders
> (`<UPSTREAM-2.2>` etc.) because no Jira keys exist.

## Steps 4–7 (prerequisites for remediation)

| Step | Result in this eval |
|------|---------------------|
| 4 – Sibling search | Proposed JQL: `project = TC AND labels = 'CVE-2026-31812' AND issuetype = 10024 AND key != TC-8001`. **Not executed, results unknown.** A same-stream `[rhtpa-2.2]` sibling would make TC-8001 a Duplicate and stop here. A `[rhtpa-2.1]` sibling would get a "Related" link (after checking existing links) and own RHTPA 2.1.0/2.1.1. |
| 4.3 – Cross-CVE overlap | **Skipped.** The Upstream Affected Component, PS Component, and Stream fields are not configured. |
| 4.4 – Preemptive reconciliation | Proposed JQL: `project = TC AND issuetype = Task AND labels = 'security-preemptive' AND labels = 'CVE-2026-31812'`. Filter on `(rhtpa-2.2)`. **Not executed.** A match would be linked with Depend, lose its `security-preemptive` label, and Step 8 task creation for 2.2.x would be skipped. |
| 5 – Lifecycle | The product pages URL `https://access.example.com/product-life-cycle/rhtpa` was **not fetched**. The plan below assumes 2.2.x and 2.1.x are supported, pending that check. EOL versions would be dropped from Affects Versions. |
| 6 – Already fixed | Depends on the Step 4 results (none available). Note: the fix **has already shipped in 2.2.3/2.2.4** through ordinary dependency updates, not through a resolved sibling CVE issue. That does not meet Step 6's criteria, so triage moves on to Step 8 and the engineer is asked whether 2.2.x still needs code changes (see the Case B decision point). |
| 7 – Concurrent triage | **Skipped.** The Upstream Affected Component field is not configured. |

## Step 7.5 – Release Jira Orchestration (confirmations pending)

Scope: one release family per affected stream. Only **non-preemptive** remediation is
linked to release Jira, so this applies to the in-scope stream **2.2.x**. 2.1.x tasks, if
any, are preemptive (Case A) and are not linked to a release Task.

### 7.5.1 – Release Epic for 2.2.x

1. Proposed search (**not executed**, so no release evidence is available):
   ```
   jira.search_jql("project = TC AND issuetype = Epic AND summary ~ 'RHTPA 2.2' AND summary ~ 'Release Tasks' ORDER BY created DESC", fields: ["summary","status"], maxResults: 5)
   ```
2. If an Epic is found (for example `RHTPA 2.2.5 Release Tasks`), take its exact version
   from the summary and reuse it. No creation is needed.
3. If none is found, the engineer must confirm the **exact Epic version**. That
   confirmation is individual and cannot be skipped:
   ```
   No release Epic found for stream 2.2.x.

   Proposed version: RHTPA 2.2.5 Release Tasks
   (based on latest released version 2.2.4 in supportability matrix)

   Options:
   1. Accept — create Epic with version 2.2.5
   2. Specify different version
   3. Skip — do not create release Jira for this stream

   Choose (1/2/3):
   ```
   The proposed 2.2.5 is the default patch bump from the latest matrix row. The matrix is
   156 days stale, so a later 2.2.x release may already exist. That makes the engineer's
   confirmation of the exact version essential.
4. Only after **Accept** or **Specify** would the Epic be created (summary
   `RHTPA <confirmed-version> Release Tasks`, labels `ai-generated-jira`, TC-8001's security
   level), followed by its description digest comment. **On Skip:** remediation Tasks are
   still proposed but not linked to any release Task.

### 7.5.2 – Child release Task (separate confirmation)

Once the Epic is found or confirmed, search for
`parent = <release-epic> AND summary ~ 'RHTPA <version> CVE triage'`. If nothing is found,
a **second, separate** confirmation is required. Approving the Epic does not approve the
Task:
```
No release Task found under <release-epic-key>.

Proposed: Create "RHTPA <version> CVE triage" as child of <release-epic-key>

Proceed? (Yes / No)
```
Only after **Yes** would the Task be created (parent = Epic, labels `ai-generated-jira`,
TC-8001's security level), followed by its digest comment.

**Current state: pending.** No release evidence was retrieved and no confirmation was
given, so the release Epic and Task are **unresolved pending work**. Nothing has been
created and no release key is claimed.

### 7.5.3 – Cross-CVE dedup decision

**Decision: dedup SKIPPED.** The prerequisite is not met, because the Upstream Affected
Component custom field is not configured in Security Configuration. Step 8 therefore
continues with normal task creation for 2.2.x. TC-8001 is **not** linked to any existing
remediation Task, and no dedup match is claimed.

For reference, with the field configured and release evidence available, the procedure
would:
1. Read the release Task's **Blocks** links to get the remediation Tasks blocking it.
2. For each of those Tasks, follow its **Depend** links to the originating CVE
   Vulnerability issues.
3. Compare each originating CVE's Upstream Affected Component with TC-8001's value.
4. Fall back to a library-name summary match ("quinn-proto" in the Task summary) **only
   when the Depend link or the component field on the originating CVE is missing**. A
   component value that is present but different is a known non-match. It does not count
   as dedup and does not trigger the fallback.
5. On a match, skip creation, link TC-8001 → covering Task (Depend), link release Task →
   TC-8001 (Related), and add the `CVE-2026-31812` label to the covering Task while keeping
   its existing labels. Each step needs confirmation.

Missing release evidence is never filled in, and it is not treated as proof that no
covering Task exists. In this run, dedup is skipped by configuration.

## Step 8 – Remediation decision

```
Supported versions affected?     YES (2.2.0, 2.2.1, 2.2.2 in scope; 2.1.0, 2.1.1 out of scope)
Issue scoped?                    YES → stream 2.2.x
Other streams affected?          YES → 2.1.x  → Case A (cross-stream) + Case B
Ecosystem                        Cargo → source dependency → 2 tasks per stream
Dedup (7.5.3)                    skipped (field not configured) → create tasks
```

### Case B decision point for 2.2.x (engineer input required)

Releases 2.2.3 and 2.2.4 (tags `v0.4.11`, `v0.4.12`) already ship quinn-proto 0.11.14, so
`release/0.4.z` very likely already has the fix (Step 2.5 is unconfirmed because the branch
HEAD was not inspected). Options:
1. **Create the 2 remediation Tasks below.** This is the skill's default for a scoped,
   affected stream. If HEAD is confirmed ≥ 0.11.14, use the **dependency-bump** variant of
   Task 1 (it then mainly verifies the lock file), and Task 2 makes sure the next 2.2.x build
   pins backend ≥ `v0.4.11`.
2. **Treat 2.2.x as already remediated** (fix shipped in 2.2.3) and record that in the
   summary comment instead of creating Tasks.

The proposal below follows option 1, the standard upstream backport + downstream pair.

---

### Task 1 (2.2.x) — Upstream backport

- **Summary:** `Remediate CVE-2026-31812: bump quinn-proto to 0.11.14 (rhtpa-2.2)`
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-31812`
- **Security level:** copied from TC-8001 (read live; omitted only if TC-8001 has none)
- **Placeholder key:** `<UPSTREAM-2.2>`

```
## Repository

backend (rhtpa-backend — https://github.com/rhtpa/rhtpa-backend)

## Target Branch

release/0.4.z

## Description

Remediate CVE-2026-31812: quinn-proto panics when a remote peer sends a QUIC STREAMS
frame requesting an excessive number of streams (denial of service, CVSS 7.5).
The vulnerable dependency (quinn-proto < 0.11.14) must be updated to the fixed
version (0.11.14+).

Affected versions: RHTPA 2.2.0 (quinn-proto 0.11.9), RHTPA 2.2.1 (0.11.12),
RHTPA 2.2.2 (retag of 2.2.1, 0.11.12). Not affected: RHTPA 2.2.3, 2.2.4 (0.11.14).
Source commit(s): v0.4.5, v0.4.8 (backend tags from security-matrix.md)

Upstream fix: https://github.com/quinn-rs/quinn/pull/2048
Advisory: https://github.com/advisories/GHSA-2026-qp73-x4mq

## Implementation Notes

- Target branch: release/0.4.z
- **Dependency type**: to be confirmed. Triage did not classify direct vs transitive
  (requires Cargo.toml inspection). Use the matching approach below.
- Tags v0.4.11 and v0.4.12 on this line already resolve quinn-proto 0.11.14. First check
  `release/0.4.z:Cargo.lock`. If HEAD is already >= 0.11.14, no bump is needed: confirm
  it and close this task with that evidence.
- If the vulnerable dependency turns out to be dev-only or build-only, the remediation
  priority is Normal regardless of CVE severity. Add the `dev-dependency` label to the task.

### Remediation approach (direct dependency)

- Update quinn-proto dependency to >= 0.11.14 in Cargo.lock (`cargo update -p quinn-proto`)
- If a direct bump introduces breaking changes, assess whether a code-level
  workaround is viable (see upstream changelog)

### Remediation approach (transitive dependency)

**Preferred: bump the direct dependency**
- Identify the direct dependency that pulls in quinn-proto (e.g. via `cargo tree -i quinn-proto`)
- Bump it to a version whose transitive closure includes quinn-proto >= 0.11.14
- Verify the bump does not introduce breaking API changes

**Fallback: pin the transitive dependency directly**
- `cargo add quinn-proto@0.11.14` to override the transitive resolution
- Document why the direct dep bump was not viable in the PR description

## Acceptance Criteria

- [ ] quinn-proto dependency is >= 0.11.14 in Cargo.lock on release/0.4.z
- [ ] No other dependency conflicts introduced
- [ ] Existing tests pass

## Test Requirements

- [ ] Existing test suite passes with the updated dependency

## Dependencies

- Depends on: TC-8001 (parent tracking issue)
```

### Task 2 (2.2.x) — Downstream propagation (blocked by Task 1)

- **Summary:** `Propagate CVE-2026-31812 fix: update backend ref in rhtpa-release.0.4.z (rhtpa-2.2)`
- **Labels:** `ai-generated-jira`, `Security`, `CVE-2026-31812`
- **Security level:** copied from TC-8001
- **Placeholder key:** `<DOWNSTREAM-2.2>`

```
## Repository

rhtpa-release.0.4.z (git.example.com/rhtpa/rhtpa-release.0.4.z)

## Target Branch

main

## Description

Update backend reference in rhtpa-release.0.4.z to pick up the CVE-2026-31812 fix
from <UPSTREAM-2.2>.

The upstream backport (<UPSTREAM-2.2>) bumps quinn-proto to 0.11.14 on release/0.4.z.
Once that PR merges, update the source pinning in this Konflux release repo so the
next build ships the fix.

## Implementation Notes

- Source pinning method: backend is pinned via `artifacts.lock.yaml` (download URL
  contains the tag, e.g. `v0.4.12`)
- **Dependency type**: carried forward from <UPSTREAM-2.2>
- Update the backend reference to the merged commit or new release tag. It must be a
  tag >= v0.4.11 (the first tag shipping quinn-proto 0.11.14).
- If the upstream fix pinned quinn-proto directly (fallback approach), verify the
  pinning is reflected in the downstream build's Cargo.lock after the reference update
- Verify the Konflux build pipeline triggers successfully

## Acceptance Criteria

- [ ] backend reference in artifacts.lock.yaml updated to include the fix
- [ ] Konflux rebuild triggers new container image

## Test Requirements

- [ ] Container image builds successfully with the updated reference

## Dependencies

- Depends on: <UPSTREAM-2.2> (upstream backport must merge first)
- Depends on: TC-8001 (parent tracking issue)
```

Coordination Guidance is **not included** in either Task because the Source Repositories
table has no Deployment Context column (the backward-compatibility rule).

### Proposed creation and linkage sequence for 2.2.x (each step after confirmation)

1. Create `<UPSTREAM-2.2>`, then post its description digest comment
   (`[sdlc-workflow] Description digest: sha256-…`) before any link.
2. Create `<DOWNSTREAM-2.2>`, then post its digest comment.
3. Link TC-8001 → `<UPSTREAM-2.2>` (**Depend**) and TC-8001 → `<DOWNSTREAM-2.2>` (**Depend**).
4. Link `<UPSTREAM-2.2>` → `<DOWNSTREAM-2.2>` (**Blocks**: the upstream task blocks the
   downstream task).
5. Only if Step 7.5 produced a release Task (currently pending): link each remediation
   Task → release Task (**Blocks**: remediation inward, release Task outward), and link
   release Task → TC-8001 (**Related**).
6. Transition TC-8001 to In Progress only if the workflow has one. TC Vulnerabilities use
   `ASSIGNED`/`POST`/`MODIFIED`, so once the Step 0.7 transition to `ASSIGNED` is applied,
   this is skipped. Assignment was already proposed in Step 0.7.
7. Comment on TC-8001: "Remediation tasks created: `<UPSTREAM-2.2>` (upstream backport),
   `<DOWNSTREAM-2.2>` (downstream propagation, blocked by `<UPSTREAM-2.2>`)", ending with the
   Comment Footnote.

---

## Case A — Cross-stream impact (2.1.x)

### Proposed cross-stream comment on TC-8001

```
Cross-stream impact: quinn-proto < 0.11.14 also affects stream(s) 2.1.x
(RHTPA 2.1.0 and 2.1.1 ship quinn-proto 0.11.9 at v0.3.8 / v0.3.12)
based on lock file analysis.
These streams are tracked by companion issues (see Related links)
or may require separate PSIRT triage.

---
This comment was AI-generated by sdlc-workflow/triage-security v0.14.1.
```

### Preemptive tasks for 2.1.x (conditional)

These apply **only if** the Step 4 sibling search (not executed) finds no `[rhtpa-2.1]`
Vulnerability issue for CVE-2026-31812. If such a sibling exists, no 2.1.x Tasks are
created, and 2.1.x is triaged through that issue.

Shared differences from the 2.2.x Tasks: labels add `security-preemptive`; they link to
TC-8001 with **Related** (not Depend); they are not linked to release Jira; and each
Description starts with:

```
> **Preemptive remediation**: This task was created proactively from cross-stream
> impact analysis of TC-8001 (stream 2.2.x).
> No stream-specific CVE Jira exists yet for this stream. When PSIRT creates one,
> this task will be linked and the `security-preemptive` label removed.
```

**Task 3 (2.1.x, preemptive) — Upstream backport** `<UPSTREAM-2.1>`
- Summary: `Remediate CVE-2026-31812: bump quinn-proto to 0.11.14 (rhtpa-2.1)`
- Labels: `ai-generated-jira`, `Security`, `CVE-2026-31812`, `security-preemptive`
- Repository: `backend` (rhtpa-backend). Target Branch: `release/0.3.z`
- Description: same as Task 1, with affected versions RHTPA 2.1.0 (0.11.9 @ v0.3.8) and
  RHTPA 2.1.1 (0.11.9 @ v0.3.12). Source commits: v0.3.8, v0.3.12. No released 2.1.x tag
  ships the fix, so a real backport is expected.
- Implementation Notes, Acceptance Criteria (quinn-proto >= 0.11.14 on `release/0.3.z`),
  Test Requirements: as in Task 1.
- Dependencies: Related to TC-8001 (originating CVE, stream 2.2.x).

**Task 4 (2.1.x, preemptive) — Downstream propagation** `<DOWNSTREAM-2.1>`
- Summary: `Propagate CVE-2026-31812 fix: update backend ref in rhtpa-release.0.3.z (rhtpa-2.1)`
- Labels: `ai-generated-jira`, `Security`, `CVE-2026-31812`, `security-preemptive`
- Repository: `rhtpa-release.0.3.z`. Target Branch: `main`
- Description and Implementation Notes: as in Task 2 (pinning via `artifacts.lock.yaml`,
  current tag `v0.3.12`), picking up the fix from `<UPSTREAM-2.1>`.
- Dependencies: Depends on `<UPSTREAM-2.1>`. Related to TC-8001.

Linkage, after confirmation: digest comments first, then TC-8001 ↔ each 2.1.x Task
(**Related**), and `<UPSTREAM-2.1>` → `<DOWNSTREAM-2.1>` (**Blocks**). Then a comment on
TC-8001:
```
Preemptive remediation tasks created for streams without CVE Jiras:
- 2.1.x: <UPSTREAM-2.1>, <DOWNSTREAM-2.1> (security-preemptive)
...
---
This comment was AI-generated by sdlc-workflow/triage-security v0.14.1.
```

---

## Pre-creation checklist

- [x] Task count per stream: Cargo is a source dependency, so 2 Tasks for 2.2.x and 2
      (conditional) for 2.1.x
- [x] Cross-stream coverage: 2.1.x gets either preemptive Tasks or its existing sibling CVE
      issue (pending the Step 4 search)
- [x] Link types: Depend (2.2.x Tasks ↔ TC-8001), Related (preemptive 2.1.x ↔ TC-8001),
      Blocks (upstream → downstream)
- [x] Preemptive labels on 2.1.x Tasks
- [x] Coordination guidance: left out because the Deployment Context column is absent
- [ ] Release Jira linking: **pending**. The Step 7.5 Epic and Task need searches and
      individual confirmations. No release Task exists yet in this plan.
- [x] Dedup consistency: dedup skipped (field not configured), so no stream is marked dedup'd

## Post-Triage Summary (proposed, after all confirmed actions)

1. Add the label `ai-cve-triaged` to TC-8001.
2. Post a summary comment on TC-8001 containing: the version impact table; the Affects
   Versions correction `[RHTPA 2.0.0] → [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]`; the
   outcome (remediation proposed); keys of the Tasks actually created; release Epic/Task
   keys if they were confirmed and created (otherwise "release Jira pending/skipped");
   "Dedup: skipped — Upstream Affected Component field not configured"; and an ADF
   @mention of the TC-8001 reporter (account ID read from the issue). End with:
   ```
   ---
   This comment was AI-generated by sdlc-workflow/triage-security v0.14.1.
   ```

**Reminder:** every action in this file is a proposal awaiting engineer confirmation.
No Jira operation was performed.
