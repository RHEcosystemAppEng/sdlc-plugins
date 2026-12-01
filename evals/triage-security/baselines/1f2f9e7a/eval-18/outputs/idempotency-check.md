# Idempotency Check – TC-8001 (re-run of triage-security)

Every planned triage mutation was checked against the state already on the issue
(simulated `jira.get_issue` from Step 1). Each one is already satisfied, so the
skill skips it.

## Pre-existing triage artifacts detected

| # | Artifact | Evidence on TC-8001 | Step that would create it | Re-run decision |
|---|---|---|---|---|
| 1 | `ai-cve-triaged` label | Labels: `CVE-2026-31812, pscomponent:org/rhtpa-server, ai-cve-triaged` | Post-Triage Summary §1 | **SKIP**: label already present; adding it again does nothing. The label also marks the issue as already triaged, so it is excluded from discovery query 1 (`labels NOT IN (ai-cve-triaged)`) |
| 2 | Status transition (Assigned, then In Progress) | Status = **In Progress** | Step 0.8 / remediation flow | **SKIP**: the issue is already at or past Assigned, so Step 0.8 skips the transition. Status-aware handling warns: "This issue is already in In Progress. It may be actively worked on." The engineer chooses whether to proceed (verification only) or skip |
| 3 | Assignment | Assignee = engineer-a@example.com | Step 0.8 | **No change expected**: assignment re-records the current user. If the current user is engineer-a (the prior triager), it is a no-op. If the current user is someone else, overwriting another engineer's assignment must not happen silently, so it is presented for confirmation (and treated as possible concurrent ownership) |
| 4 | Affects Versions correction | Versions = RHTPA 2.2.0, RHTPA 2.2.1. The prior summary records "Affects Versions corrected to RHTPA 2.2.0, RHTPA 2.2.1" | Step 3.2 | **SKIP the already-applied correction**: the field already matches the prior run's correction and no second correction comment is posted. See the discrepancy note below about 2.2.2 |
| 5 | Remediation Task: upstream backport | Depend link → **TC-8100** "Backport quinn-proto fix to >= 0.11.14 on release/0.4.z [rhtpa-2.2]", labels `ai-generated-jira, Security, CVE-2026-31812`, In Progress | Step 8 Case B | **SKIP creation**: a Depend-linked remediation task for this CVE and stream (2.2.x) already exists. Creating it again would duplicate work that is already in progress |
| 6 | Remediation Task: downstream propagation | Depend link → **TC-8101** "Propagate quinn-proto bump to rhtpa-server release branch [rhtpa-2.2]", same labels, Open | Step 8 Case B | **SKIP creation**: it already exists. The Cargo source-dependency rule calls for 2 tasks per stream, and both exist (count satisfied) |
| 7 | Depend links CVE → tasks | `issuelinks` holds `Depend` TC-8100 and `Depend` TC-8101 | Remediation linkage | **SKIP**: the existing-link check (`type.name == "Depend"` and the key matches) finds both, logging "Depend link to TC-8100 already exists — skipping" and "Depend link to TC-8101 already exists — skipping" |
| 8 | Blocks link upstream ↔ downstream | TC-8101 carries `Blocks: TC-8100` | Remediation linkage | **SKIP**: the intra-stream Blocks relationship is already recorded |
| 9 | Description digest comment | Comment 1: `[sdlc-workflow] Description digest: sha256-md:a1b2c3d4...` posted by sdlc-workflow/triage-security | Remediation Task Creation (digest protocol) | **SKIP**: digests are posted once, right after a task is created. No task is created on this run, so no digest is posted. The existing digest is kept and not reposted |
| 10 | Post-triage summary comment | Comment 2: "Post-triage summary … Triage complete for CVE-2026-31812", with the Comment Footnote | Post-Triage Summary §2 | **SKIP**: a summary from triage-security already exists for this outcome. Posting a second identical audit comment would only add noise |
| 11 | Release Jira links (Step 7.5) | None recorded in the prior summary | Step 7.5 | **Not created on re-run**: release orchestration only runs as part of new task creation. No remediation task is being created, so there is nothing new to link. Each find-or-create also requires individual confirmation |
| 12 | Cross-CVE overlap / concurrent triage (Steps 4.3, 7) | n/a | Steps 4.3, 7 | **Skipped by configuration**: the Upstream Affected Component, PS Component and Stream field IDs are not configured in Security Configuration |
| 13 | Preemptive reconciliation (Step 4.4) | Existing tasks carry no `security-preemptive` label | Step 4.4 | **Nothing to reconcile**: TC-8100 and TC-8101 are standard Depend-linked tasks |

## Detection summary

- `ai-cve-triaged` present → the issue was triaged before. Re-triage is a verification pass, not a fresh triage.
- Status In Progress → warning shown and engineer choice required. No transition.
- 2 of 2 required Cargo remediation tasks for stream 2.2.x exist with Depend links → Case B task creation is skipped.
- Digest comment and summary comment exist → no comments are reposted.

## Discrepancies found during re-verification (reported, not auto-applied)

The re-run re-checked the evidence instead of trusting the earlier result (Important
Rule 3: do not assume Affects Versions are correct). Two findings disagree with the
prior run:

1. **RHTPA 2.2.2 is affected but missing from Affects Versions.** The matrix row for 2.2.2
   reads backend `v0.4.8` ("backend retag of 2.2.1"). Retag handling (Important Rule 5)
   carries forward the 2.2.1 result: quinn-proto 0.11.12, which is < 0.11.14, so the
   version is affected. The prior summary says "RHTPA 2.2.2 and later ship quinn-proto
   0.11.14 (not affected)". The lock file evidence contradicts that; only 2.2.3 and
   later (v0.4.11/v0.4.12) ship 0.11.14. The proposed correction is
   `Current: [RHTPA 2.2.0, RHTPA 2.2.1] → Proposed: [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]`.
   It is shown to the engineer and needs explicit confirmation (Step 3.2 / Rule 11).
   It is **not** applied automatically.
2. **The 2.1.x stream is also affected** (2.1.0 and 2.1.1 ship 0.11.9). This is outside
   the issue's `[rhtpa-2.2]` scope. Case A says to post a cross-stream impact comment and
   create preemptive tasks for streams that have no sibling CVE Jira. The prior summary
   does not mention 2.1.x and there is no cross-stream comment on the issue. The Step 4
   sibling search (JQL) was not run in this eval, so it is unknown whether a sibling
   `[rhtpa-2.1]` issue exists. This is a gap to raise with the engineer, behind the
   confirmation gate.

Neither finding repeats a prior artifact. Both are new, evidence-based proposals, and
under the skill's guardrails neither is executed without engineer approval.
