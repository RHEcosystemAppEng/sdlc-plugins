# Triage Outcome: TC-8006 (CVE-2026-31812, quinn-proto, [rhtpa-2.1])

## How Step 4.2 handled the pre-existing link

1. Step 4 sibling search returned TC-8001. Its suffix `[rhtpa-2.2]` maps to stream 2.2.x, which differs from TC-8006's 2.1.x, so TC-8001 is classified as a **cross-stream companion tracker**, not a duplicate.
2. Step 4.2 item 1 says to check for an existing link before creating one. The skill read TC-8006's `issuelinks` from the Step 1 issue data and found link **1990401**: `type.name = "Related"`, `outwardIssue.key = TC-8001`. Both conditions match (type is Related, and the inward or outward key equals the sibling key).
3. **Result: link creation skipped.** Logged:
   > "Related link to TC-8001 already exists — skipping"

   No `jira.create_link(inwardIssue: TC-8006, outwardIssue: TC-8001, type: "Related")` call is issued, so no confirmation prompt is shown for it and no duplicate link appears in Jira. Link direction does not matter: the check matches whether the sibling appears as `inwardIssue` or `outwardIssue`.
4. The rest of Step 4.2 continued as normal. The Affects Versions overlap check found no overlap ({2.1.0, 2.1.1} vs {2.2.0, 2.2.1}), and the sibling landscape table was presented, showing the link as "Related (pre-existing)".

## Remaining steps (summary)

- **Step 5 (Lifecycle):** Product pages URL not queried (simulated). 2.1.x is assumed to be within support.
- **Step 6 (Already fixed):** No resolved siblings. TC-8001 is In Progress, so this is not already fixed.
- **Step 7 (Concurrent triage):** Skipped because the Upstream Affected Component field is not configured.
- **Step 7.5 (Release Jira):** Would find or create "RHTPA 2.1.x Release Tasks" / "RHTPA <next 2.1.z> CVE triage" with individual confirmation. Not executed in this eval.
- **Step 8:**
  - **Case A** (scoped issue, other stream affected): post a cross-stream comment saying quinn-proto < 0.11.14 also affects 2.2.x (2.2.0, 2.2.1, 2.2.2-retag), tracked by companion TC-8001 (Related). 2.2.x already has its own CVE Jira, so **no preemptive tasks** are created.
  - **Case B** (2.1.x affected: 2.1.0 and 2.1.1 ship quinn-proto 0.11.9): Cargo is a source dependency, so 2 tasks are created for stream 2.1.x. The first is an upstream backport, or a dependency bump if Step 2.5 shows `release/0.3.z` already ships >= 0.11.14. The second is downstream propagation in rhtpa-release.0.3.z, blocked by the first. Both link to TC-8006 with "Depend" and to the release Task with "Blocks". TC-8006 links to the release Task with "Related".
- **Post-triage:** add the `ai-cve-triaged` label and post a summary comment with the impact table, the Affects Versions correction (2.1.0 → 2.1.0, 2.1.1), task links, a reporter @mention, and the Comment Footnote.

## Final outcome

**Remediation required for stream 2.1.x (Case A + Case B).** No duplicate closure. The pre-existing Related link to TC-8001 was detected and **reused, not re-created**, so Step 4.2 is idempotent.
