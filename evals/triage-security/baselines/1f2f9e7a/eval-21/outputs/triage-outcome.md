# Triage Outcome: TC-8020 (CVE-2026-31812, quinn-proto)

## Decision

**Paused at Step 7 (Concurrent Triage Detection). Waiting for the engineer to choose Wait, Skip or Proceed.**

The Step 7 search found TC-8019 (In Progress, assigned to engineer-b@example.com) on the same Upstream Affected Component, `quinn-proto`. The skill requires the user to choose before Step 7.5 or Step 8 runs. So no remediation tasks, release Jira links or close actions have been done.

## Findings so far

- **CVE**: CVE-2026-31812, quinn-proto < 0.11.14 (fixed in 0.11.14), CVSS 7.5, DoS.
- **Scope**: issue is scoped to stream **2.2.x** (`[rhtpa-2.2]`).
- **Ecosystem**: Cargo (source dependency → 2 tasks per affected stream).
- **Version impact**:
  - 2.2.0 (0.11.9), 2.2.1 (0.11.12), 2.2.2 (retag of 2.2.1): **affected**
  - 2.2.3, 2.2.4 (0.11.14): **not affected**
  - 2.1.0, 2.1.1 (0.11.9): **affected** (cross-stream, outside this issue's scope)
- **Affects Versions correction (proposed)**: replace `RHTPA 2.0.0` with `RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2`.
- **Warnings**: security matrix is 156 days stale (2026-06-28); external CVE enrichment not done (confidence reduced); due date 2026-07-15 has passed.

## What happens next depending on engineer choice

1. **Wait**: stop now. Re-run after TC-8019 completes. Step 4.3 will then check whether TC-8019's remediation already raises quinn-proto to >= 0.11.14 on the affected branches. If it does, link to those tasks and don't create new ones.
2. **Skip**: create no remediation tasks for TC-8020. Post a comment, with the Comment Footnote, explaining the skip because of concurrent triage TC-8019. Then do the post-triage summary (`ai-cve-triaged` label and summary comment with an @mention of the reporter).
3. **Proceed**: add the `concurrent-triage-overlap` label to TC-8020, then continue:
   - Step 7.5: find or create the release Epic and Task for 2.2.x, and run the cross-CVE dedup check. An existing quinn-proto remediation task under the release Task, such as one from TC-8019, would mean dedup and linking only.
   - Case A (scoped issue, 2.1.x also affected): post a cross-stream impact comment. Create preemptive tasks (`security-preemptive`, linked as Related) for 2.1.x if no sibling 2.1.x CVE Jira exists.
   - Case B for 2.2.x: create 2 tasks. Since 2.2.3+ already ships 0.11.14, this is likely the dependency-bump variant on `release/0.4.z` plus downstream propagation, linked as Blocks. Tasks link to TC-8020 as Depend, and to the release Task as Blocks.
   - Case C does not apply: supported versions in scope are affected.

## Jira mutations proposed (none executed)

- Assign TC-8020 to current user and transition to Assigned (Step 0.8)
- Correct Affects Versions (Step 3)
- Depending on Step 7 choice: `concurrent-triage-overlap` label, or skip comment
- Post-triage: `ai-cve-triaged` label and summary comment with Comment Footnote and reporter @mention
