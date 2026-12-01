# Triage Outcome — TC-8002 (CVE-2026-28940, serde_json)

## Decision

**Case C: No supported versions affected. Recommend closing as Not a Bug,
with VEX Justification "Component not Present".**

Every supported version in both streams (2.1.0 to 2.1.1 and 2.2.0 to 2.2.4) ships
serde_json 1.0.137, 1.0.138 or 1.0.139. All of these are above the CVE's
affected range (< 1.0.135). The fix (the default recursion limit of 128) is already
in every shipped build. No remediation Tasks are needed.

## Step-by-step results

| Step | Result |
|---|---|
| 0 Config | Valid; VEX field customfield_12345 configured |
| 0.3 Matrix staleness | **Stale**: last updated 2026-06-28, 156 days ago. Warned; proceeded. A refresh is recommended to catch any releases after June 2026 |
| 0.8 Assign/transition | Proposed: assign to current user; New → Assigned |
| 1 Data extraction | CVE-2026-28940, serde_json < 1.0.135, fixed 1.0.135, scoped to 2.2.x, Cargo |
| 1.5 Enrichment | MITRE/OSV not queried (eval constraint); used Jira description threshold with reduced confidence. Every version is at least 2 patch releases above the fix, so the outcome holds |
| 1.7 Embargo | Skipped (no policy URL; CVSS 5.3 < 7.0) |
| 2 Version impact | 0/7 versions affected; see version-impact.md |
| 3 Affects Versions | PSIRT value `RHTPA 2.2.0` is incorrect: 2.2.0 ships serde_json 1.0.138 |
| 4 Duplicates/siblings | JQL not run (no Jira access). No sibling data supplied, so no duplicates or companions are known. 4.3 skipped (Upstream Affected Component field not configured). 4.4: no preemptive tasks known |
| 5 Lifecycle | Product pages not fetched. Not relevant to the outcome because no version is affected |
| 6 Already fixed (sibling) | No resolved siblings known, so the sibling "already fixed" path does not apply. The vulnerable version is simply not shipped (patched dependency in every version), which is Case C, not a sibling closure |
| 7 Concurrent triage | Skipped (Upstream Affected Component field not configured) |
| 7.5 Release Jira | Not applicable: no affected streams, so no remediation to group |
| 8 Remediation | Case C: close as Not a Bug |

## Proposed Jira Actions (each needs engineer confirmation; none were executed)

1. **Assign and transition** TC-8002: assignee = current user; transition
   New → Assigned (transition ID looked up dynamically).

2. **Affects Versions correction** (Step 3, scoped to 2.2.x):
   `Current: [RHTPA 2.2.0] → Proposed: []` (no affected versions in 2.2.x).
   Version IDs come from `getJiraIssueTypeMetaWithFields`, not hardcoded. If
   the Jira workflow requires Affects Versions to be non-empty on close, keep
   RHTPA 2.2.0 and rely on the comment and VEX justification below. Correction
   comment (with Comment Footnote; no ProdSec @mention because none is configured):
   > Corrected Affects Versions: [RHTPA 2.2.0] → [none]. Based on lock file
   > analysis at pinned commits from security-matrix.md, RHTPA 2.2.0 (backend
   > v0.4.5) ships serde_json 1.0.138, which is outside the affected range
   > (< 1.0.135). Scoped to stream 2.2.x per issue suffix.

3. **Not-affected comment** (Case C, with Comment Footnote):
   > No supported versions ship a vulnerable version of serde_json.
   > Version impact analysis:
   >
   > | Version | serde_json | Affected? |
   > |---|---|---|
   > | 2.1.0 | 1.0.137 | NO |
   > | 2.1.1 | 1.0.137 | NO |
   > | 2.2.0 | 1.0.138 | NO |
   > | 2.2.1 | 1.0.138 | NO |
   > | 2.2.2 | same as 2.2.1 (retag) | NO |
   > | 2.2.3 | 1.0.139 | NO |
   > | 2.2.4 | 1.0.139 | NO |
   >
   > All supported versions ship serde_json 1.0.137 to 1.0.139, which is outside
   > the affected range (< 1.0.135; fixed in 1.0.135).

4. **Set VEX Justification** `customfield_12345` = **Component not Present**.
   This is the skill's default when lock-file analysis shows the vulnerable
   package version is not included. Only the patched serde_json is shipped.

5. **Transition** TC-8002 to **Closed**, resolution **Not a Bug**.

6. **Add label** `ai-cve-triaged`.

7. **Post-triage summary comment** with Comment Footnote (skill `triage-security`)
   containing: the version impact table, the Affects Versions correction
   (RHTPA 2.2.0 → none), outcome "Closed as Not a Bug (Component not Present)", "no
   remediation tasks created", "no release Jira (no affected streams)", "no dedup
   actions", and an ADF @mention of the issue reporter (the PSIRT analyst).

**Not performed:** no remediation Tasks, no cross-stream comment (2.1.x is also
unaffected), no Vulnerability issues created, no release Epic or Task.

## Caveats to resolve in a live run

- Refresh the stale matrix (156 days old) and confirm no newer 2.1.x/2.2.x
  release has gone back to serde_json < 1.0.135. This is unlikely, since the
  version only increases across tags.
- Confirm through Jira whether a development stream (unreleased RHTPA version)
  exists, and check its `Cargo.lock` at branch HEAD.
- Run the Step 4 sibling JQL to confirm there is no same-stream duplicate.
- Cross-check the fix threshold against MITRE and OSV.
