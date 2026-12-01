# Triage Outcome: TC-8021 (CVE-2026-55123, tokio, [rhtpa-2.1])

## Summary

TC-8021 is the stream-specific Vulnerability issue for 2.1.x. A proactive remediation task,
**TC-8022**, already exists for this CVE and stream. A prior triage of TC-8020 (stream
[rhtpa-2.2]) created it under Step 8 Case A. Step 4.4 adopts that task as TC-8021's standard
remediation task and creates no new one.

## How the existing preemptive task was reconciled

1. **Found.** The Step 4.4 JQL query (`labels = 'security-preemptive' AND labels = 'CVE-2026-55123'`)
   returned TC-8022.
2. **Matched to the stream.** TC-8022's summary ends in `(rhtpa-2.1)`, which matches TC-8021's
   suffix `[rhtpa-2.1]`. Its summary target, tokio 1.42.0, equals the fix threshold. It is Open.
3. **Linked.** Proposed `Depend` link TC-8021 -> TC-8022, the standard link type for a CVE Jira's
   own remediation. The Case A `Related` link from TC-8022 to TC-8020 stays as provenance.
4. **Relabeled.** Proposed removing `security-preemptive` from TC-8022. The remaining labels are
   `ai-generated-jira`, `Security`, `CVE-2026-55123`. The task is no longer preemptive because it
   now has its own CVE Jira.
5. **Recorded.** Stream 2.1.x is flagged "remediation exists" so Step 8 skips task creation.

All Jira mutations above need explicit engineer confirmation in interactive mode. None was
executed in this eval.

## Effect on the remaining steps

- **Step 3 (Affects Versions):** No change proposed. RHTPA 2.1.0 and 2.1.1 are the only 2.1.x
  versions in the matrix and match the PSIRT values. The eval data has no tokio lock file
  entries, so lock file confirmation through `git show v0.3.8:Cargo.lock` and
  `git show v0.3.12:Cargo.lock` is still outstanding.
- **Step 4.2:** Proposed `Related` link TC-8021 <-> TC-8020 (cross-stream companion).
- **Step 4.3:** Skipped because the custom fields are not configured in Security Configuration.
- **Step 5 (Lifecycle):** The product pages check would confirm 2.1.0 and 2.1.1 are supported.
  It was not fetched in this eval.
- **Step 6 (Already fixed):** TC-8020 is not resolved as far as the provided data shows, so there
  is no already-fixed closure.
- **Step 7 (Concurrent triage):** Skipped because the Upstream Affected Component field is not
  configured.
- **Step 7.5 (Release Jira):** Find or create "RHTPA 2.1.x Release Tasks" and its
  "CVE triage" task. TC-8022 is now non-preemptive, so it should be linked to the release Task
  with `Blocks`, and TC-8021 linked to it with `Related`.
- **Step 8:**
  - **Case B** (the issue's own stream 2.1.x is affected): **no new tasks created**, because
    Step 4.4 reconciliation found TC-8022. The pre-creation checklist passes: no duplicate
    remediation task for 2.1.x, TC-8021 -> TC-8022 uses Depend, and no preemptive label remains
    on a task that has its own CVE Jira.
  - **Case A** (other streams): 2.2.x already has its own CVE Jira (TC-8020), so no preemptive
    task is needed. At most, the cross-stream impact comment would be posted.
  - **Follow-up for the engineer:** The skill normally expects 2 tasks per stream for a Cargo
    dependency (bump plus downstream propagation). Only TC-8022 (the bump) was returned. Check
    whether a matching downstream propagation task exists for rhtpa-2.1, for example one that
    the preemptive label search missed.
  - **Case C:** Does not apply.

## Post-triage (proposed)

- Add label `ai-cve-triaged` to TC-8021.
- Post a summary comment on TC-8021 covering:
  - the version impact table, with tokio lock file evidence still pending
  - no Affects Versions change
  - outcome: remediation tracked by the existing task TC-8022, reconciled from preemptive
  - the Related link to TC-8020
  - release Jira references
  - an @mention of the reporter
  - the Comment Footnote (`triage-security`)

## Caveats

- The security matrix Last-Updated date is 2026-06-28, 156 days old, past the 14-day threshold.
  The engineer was warned and the run proceeded.
- The due date of 2026-08-15 has already passed.
- No tokio versions were invented. Version impact rests on PSIRT's Affects Versions and on the
  prior cross-stream triage that created TC-8022. It needs `git show` confirmation.
