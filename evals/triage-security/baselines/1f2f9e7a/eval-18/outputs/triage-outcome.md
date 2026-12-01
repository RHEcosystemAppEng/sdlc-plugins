# Triage Outcome – TC-8001 re-run

## Result: no new Jira mutations (idempotent re-run)

| Planned action | Executed on re-run? | Reason |
|---|---|---|
| Assign to current user | No (no-op / confirm) | Already assigned to engineer-a. If engineer-a is the current user, nothing changes. Otherwise the reassignment needs confirmation |
| Transition to Assigned / In Progress | No | Status is already In Progress, past Assigned. Step 0.8 skips the transition |
| Affects Versions correction (prior one) | No | The field already holds the prior run's corrected value (RHTPA 2.2.0, 2.2.1) |
| Affects Versions correction comment | No | No correction is applied, so no comment |
| Sibling / overlap links (Steps 4.2–4.3) | No | No new siblings confirmed in this eval. Step 4.3 is skipped by configuration. The existing-link checks would skip any duplicate |
| Preemptive reconciliation (Step 4.4) | No | No `security-preemptive` tasks |
| Release Jira (Step 7.5) | No | No new remediation task to link. Each find-or-create needs individual confirmation |
| Create remediation tasks (Case B) | No | TC-8100 (upstream backport) and TC-8101 (downstream propagation) already exist and are Depend-linked. That meets the Cargo requirement of 2 tasks per stream |
| Depend / Blocks links | No | Already present (CVE→TC-8100, CVE→TC-8101, TC-8101 Blocks TC-8100) |
| Description digest comment | No | Digests are posted only right after a task is created. None is created, and a digest comment already exists |
| `ai-cve-triaged` label | No | Already present |
| Post-triage summary comment | No | A summary from triage-security, with the footnote, already exists. A duplicate is not posted |

**Mutation count: 0.** Running the skill a second time leaves TC-8001 and its tasks
unchanged: no duplicate tasks, links, labels, digests or comments.

## Why the second run is a no-op

1. **The label marks prior triage.** `ai-cve-triaged` means the full 8-step pipeline
   already finished for this issue. Discovery mode would not even list it as untriaged.
2. **Status-aware handling.** In Progress triggers the "already in progress" warning.
   The engineer either skips the issue or proceeds with a verification-only pass. In
   both cases no transition happens because the issue is already past Assigned.
3. **Each write is checked first.** Links are checked against `issuelinks` by type and
   key. Tasks are checked against the existing Depend-linked tasks for the CVE and
   stream. Labels and Affects Versions are compared with their current values. Comments
   are checked against the existing digest and summary comments from triage-security.
   Every planned write is already satisfied, so each one is skipped.
4. **Digest and summary are tied to creation.** The digest protocol runs only after a
   task is created, and the summary records the outcome of a triage that changed
   something. With no new tasks and no changes, neither runs again.
5. **Confirmation gate.** Every Jira mutation needs explicit engineer approval, so a
   re-run cannot write anything silently or in bulk.

## Findings for the engineer (proposals only, not executed)

Re-checking the evidence turned up two items the prior run appears to have missed.
They are new proposals, not repeats of earlier artifacts, and they need explicit
confirmation before any write:

- **Possible Affects Versions gap: RHTPA 2.2.2.** The matrix marks 2.2.2 as a backend
  retag of 2.2.1 (tag v0.4.8 → quinn-proto 0.11.12 < 0.11.14), so 2.2.2 is affected.
  The prior summary called it not affected. Proposed change:
  `[RHTPA 2.2.0, RHTPA 2.2.1] → [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]`. The existing
  remediation tasks (bump to >= 0.11.14 on release/0.4.z) already cover the fix for
  2.2.2, so no extra task is needed.
- **Cross-stream impact on 2.1.x is not documented.** 2.1.0 and 2.1.1 ship quinn-proto
  0.11.9. Case A would post a cross-stream impact comment and, if no `[rhtpa-2.1]`
  sibling CVE Jira exists, create preemptive tasks linked as Related. The sibling search
  was not run in this eval.
- **Stale matrix.** security-matrix.md was last updated 2026-06-28, 156 days ago.
  Refreshing it is recommended before acting on version-impact results.

If the engineer declines these proposals, or chooses "skip" at the In Progress warning,
the run ends with zero mutations.
