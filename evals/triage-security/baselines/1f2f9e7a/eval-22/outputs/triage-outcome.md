# Triage Outcome: TC-8021 (CVE-2026-31812, quinn-proto)

## Summary

**Outcome: Affected. Remediation needed.** This is Case A (cross-stream impact) together
with Case B (remediation tasks for the 2.2.x scope). The issue is **not** closed.

- Scope: 2.2.x (`[rhtpa-2.2]`).
- Affected in scope: 2.2.0 (0.11.9), 2.2.1 (0.11.12), 2.2.2 (retag of 2.2.1).
- Not affected in scope: 2.2.3 and 2.2.4. Both ship quinn-proto 0.11.14, which is the fixed version.
- Out of scope but also affected: the whole 2.1.x stream (2.1.0 and 2.1.1 ship 0.11.9).
- Step 7: no concurrent triage was found on quinn-proto. Triage proceeds without the
  `concurrent-triage-overlap` label.

## Step-by-step decisions

| Step | Decision |
|---|---|
| 0 | Configuration is valid. Upstream Affected Component field customfield_10632 is configured. |
| 0.3 | The matrix is stale (last updated 2026-06-28, 156 days ago). The engineer gets a warning. The eval assumes "Proceed anyway". |
| 0.8 | Proposed: assign TC-8021 to the current user and move it from New to Assigned (needs confirmation). |
| 1 / 1.5 | Fix threshold is 0.11.14, taken from the Jira description. External enrichment was not run, so confidence is reduced. |
| 1.7 | Skipped because no embargo policy URL is configured. CVSS is 7.5. |
| 2 | Version impact table is in data-extraction.md. |
| 3 | Proposed: change Affects Versions from RHTPA 2.0.0 to RHTPA 2.2.0, 2.2.1 and 2.2.2 (needs confirmation; the comment includes the footnote). |
| 4 | No sibling or duplicate data was provided, so no duplicates were assumed. Step 4.3 cross-CVE overlap ran on quinn-proto and found no known overlap. |
| 5 | No lifecycle data was provided. All matrix versions are treated as supported. |
| 6 | No resolved siblings, so this is not an already-fixed case. |
| 7 | JQL returned 0 results. Triage proceeds silently and no label is added. |
| 7.5 | Find or create the release Epic and Task for the next 2.2.x release (default next patch is RHTPA 2.2.5, "RHTPA 2.2.5 Release Tasks" / "RHTPA 2.2.5 CVE triage"). Each creation needs individual confirmation. Cross-CVE dedup on quinn-proto found no existing remediation task. |
| 8 | Case A plus Case B. Details are below. |

## Step 8 – Remediation

### Case A: cross-stream impact (scoped issue, 2.1.x also affected)

1. Post a cross-stream comment on TC-8021 (with the footnote):
   "Cross-stream impact: quinn-proto < 0.11.14 also affects stream(s) 2.1.x based on
   lock file analysis (2.1.0 and 2.1.1 ship 0.11.9). These streams are tracked by companion
   issues (see Related links) or may require separate PSIRT triage."
2. Check for a sibling CVE-2026-31812 Vulnerability issue for 2.1.x. None was provided
   in the eval data, so preemptive tasks are proposed for 2.1.x:
   - Upstream backport task for `rhtpa-backend` on `release/0.3.z`: bump quinn-proto to
     >= 0.11.14. No fixed version is known on that branch yet.
   - Downstream propagation task in `rhtpa-release.0.3.z`. It is blocked by the upstream task.
   - Both tasks get the `security-preemptive` label and a "Related" link to TC-8021.
     They are not linked to release Jira.
3. Post a comment on TC-8021 that lists the preemptive tasks.

### Case B: 2.2.x remediation (source dependency, fix available upstream)

`release/0.4.z` already ships quinn-proto 0.11.14 (from v0.4.11 onward), so the
**dependency bump + downstream propagation** variant applies:
- Task 1: dependency bump or verification in `rhtpa-backend` on `release/0.4.z`. Confirm the branch
  HEAD resolves quinn-proto >= 0.11.14. If it does not, run `cargo update -p quinn-proto`.
- Task 2: downstream propagation in `rhtpa-release.0.4.z`. It is blocked by Task 1.
- Link both tasks to TC-8021 with "Depend". Link Task 1 to Task 2 with "Blocks". Link each
  remediation Task to the release Task with "Blocks", and link TC-8021 to the release Task
  with "Related".
- After each task is created, post a description digest comment.
- Deployment context is `upstream` (the default). Use the coordination guidance for that context.

Note for the engineer: the newest 2.2.x releases (2.2.3 and 2.2.4) already contain the fix.
The 2.2.x tasks therefore mostly confirm that the fix carries into the next release. The
engineer may decide that the affected 2.2.0–2.2.2 builds are superseded by 2.2.3 and later.

### Not Case C

Supported versions are affected, so closing as Not a Bug does not apply. The VEX
Justification field is not set.

## Post-triage

- Add the `ai-cve-triaged` label to TC-8021.
- Post a summary comment that contains:
  - the version impact table
  - the Affects Versions correction
  - the outcome
  - the remediation and preemptive task keys
  - the release Epic and Task keys
  - the dedup result (none)
  - an @mention of the reporter
  - the Comment Footnote (`triage-security`)
- Every Jira mutation above needs explicit engineer confirmation. None were run in this eval.
