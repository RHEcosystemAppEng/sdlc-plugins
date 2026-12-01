# TC-8003 — Step 4 Duplicate, Sibling, Overlap, and Reconciliation Check

## Sibling search (simulated)

```
jira.search_jql(
  "project = TC AND labels = 'CVE-2026-31812' AND issuetype = 10024 AND key != TC-8003"
)
```

Result (provided by eval): 1 issue.

| Issue | Summary | Stream suffix | Stream | Status | Affects Versions |
|-------|---------|---------------|--------|--------|------------------|
| TC-7999 | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] | [rhtpa-2.2] | 2.2.x | In Progress | RHTPA 2.2.0, RHTPA 2.2.1 |
| TC-8003 (current) | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] | [rhtpa-2.2] | 2.2.x | New | RHTPA 2.2.0 |

## Classification

- TC-7999 has the same CVE label (CVE-2026-31812), the same component label (`pscomponent:org/rhtpa-server`), and the same stream suffix `[rhtpa-2.2]` -> stream 2.2.x.
- This makes it a **same-stream sibling**. It is not a cross-stream companion tracker.
- TC-7999 is **In Progress**, so it is still open.
- Different-stream siblings: none. No 2.1.x companion issue was returned.

## 4.1 — Same-stream duplicate: DETECTED

**Recommendation: close TC-8003 as Duplicate of TC-7999.**

Supporting evidence:
- Affects Versions overlap: both issues claim RHTPA 2.2.0. TC-8003's only version is a strict subset of TC-7999's [RHTPA 2.2.0, RHTPA 2.2.1].
- The version impact analysis confirms the overlap. Lock files show 2.2.0 (quinn-proto 0.11.9) and 2.2.1 (0.11.12) are vulnerable, and TC-7999 already covers both.
- TC-7999 is older and already In Progress, so it is the canonical tracker. TC-8003 is the redundant one.

Proposed actions (interactive mode; each needs engineer confirmation; none were executed in this eval):
1. Add a comment on TC-8003:
   > Duplicate of TC-7999: same CVE (CVE-2026-31812) tracked for the same stream 2.2.x ([rhtpa-2.2]). Version impact analysis confirms overlap: TC-8003 claims RHTPA 2.2.0, which TC-7999 already tracks (TC-7999 Affects Versions: RHTPA 2.2.0, RHTPA 2.2.1). Lock file analysis also shows RHTPA 2.2.2 (backend retag of 2.2.1, quinn-proto 0.11.12) is affected. That gap is noted on TC-7999.
   >
   > Comment Footnote (per `shared/comment-footnote.md`, skill `triage-security`)
2. Transition TC-8003 to Closed with resolution **Duplicate**. The transition ID is discovered dynamically via `get_transitions`.
3. Assign TC-8003 to the current user (already done in Step 0.8).
4. Link TC-8003 to TC-7999 with a Duplicate/Related link, after checking existing `issuelinks` for idempotency.

## Version overlap / gap finding for the canonical issue (TC-7999)

- Lock file analysis shows 2.2.x affected versions are **RHTPA 2.2.0, 2.2.1, 2.2.2**. 2.2.2 is a backend retag of 2.2.1 (tag v0.4.8, quinn-proto 0.11.12).
- TC-7999 lists only 2.2.0 and 2.2.1, so **RHTPA 2.2.2 is missing**.
- Recommendation: post an advisory comment on TC-7999 (with Comment Footnote) suggesting RHTPA 2.2.2 be added to its Affects Versions. The issue is In Progress and owned by another engineer, so the comment is advisory and needs confirmation. TC-8003 is not edited because it is being closed.
- RHTPA 2.2.3 and 2.2.4 ship quinn-proto 0.11.14 (the fixed version) and are NOT affected.

## Cross-stream observation (informational)

- Stream 2.1.x (RHTPA 2.1.0 and 2.1.1, quinn-proto 0.11.9) is also affected, and no 2.1.x sibling CVE Jira was found.
- TC-8003 is a duplicate, so Case A cross-stream preemptive remediation is **not** run from this issue. That belongs to the canonical tracker TC-7999's triage, or to a future PSIRT-created 2.1.x issue. The duplicate-closure comment and the TC-7999 advisory comment should mention the 2.1.x impact so it is not lost.

## 4.3 — Cross-CVE overlap detection

**Skipped.** The Upstream Affected Component, PS Component, and Stream custom fields are not configured in Security Configuration.

## 4.4 — Preemptive task reconciliation

Simulated search: `project = TC AND issuetype = Task AND labels = 'security-preemptive' AND labels = 'CVE-2026-31812'`. The eval provided no preemptive tasks, so there is nothing to reconcile. Even if one existed, it would be linked to the canonical issue TC-7999, not to the duplicate.

## Step 4 result

**Same-stream duplicate. TC-8003 duplicates TC-7999.** Triage ends with a Duplicate closure, and Steps 5 through 8 do not create remediation for TC-8003.
