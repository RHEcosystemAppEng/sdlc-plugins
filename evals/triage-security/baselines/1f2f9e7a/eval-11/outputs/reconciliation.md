# Step 4 – Duplicate, Sibling, Overlap, and Reconciliation Check: TC-8021

## 4.0 / 4.1 / 4.2 – Sibling search

JQL (would run):
```
project = TC AND labels = 'CVE-2026-55123' AND issuetype = 10024 AND key != TC-8021
```
- No same-stream (`[rhtpa-2.1]`) sibling is known, so **no duplicate closure** (4.1 does not apply).
- The issue description and TC-8022's links name **TC-8020** as the CVE-2026-55123 Vulnerability
  issue for stream `[rhtpa-2.2]`. It is a **different-stream companion tracker**, not a duplicate.
- 4.2 action (proposed, idempotent): TC-8021 has no existing issue links, so propose a
  `Related` link TC-8021 <-> TC-8020. Check Affects Versions overlap: TC-8021 carries only
  2.1.x versions (RHTPA 2.1.0, 2.1.1), so no overlap is expected with the 2.2.x issue.

| Issue | Stream | Status | Affects Versions |
|---|---|---|---|
| TC-8020 | 2.2.x | (per Jira) | (2.2.x versions) |
| TC-8021 <- | 2.1.x | New | RHTPA 2.1.0, RHTPA 2.1.1 |

## 4.3 – Cross-CVE overlap detection

**Skipped.** Security Configuration in CLAUDE.md does not declare the Upstream Affected Component,
PS Component, or Stream custom fields, and this step needs all three.

## 4.4 – Preemptive task reconciliation

### 1. Search

```
jira.search_jql(
  "project = TC AND issuetype = Task AND labels = 'security-preemptive' AND labels = 'CVE-2026-55123' ORDER BY created DESC",
  fields: ["summary", "status", "labels", "issuelinks"]
)
```

Result (provided):

| Key | Summary | Status | Labels | Links |
|---|---|---|---|---|
| TC-8022 | Remediate CVE-2026-55123: bump tokio to 1.42.0 (rhtpa-2.1) | Open | ai-generated-jira, Security, CVE-2026-55123, security-preemptive | Related -> TC-8020 (originating CVE, stream [rhtpa-2.2]) |

### 2. Filter by stream

- Current issue stream suffix: `rhtpa-2.1`.
- TC-8022's summary contains `(rhtpa-2.1)`, so it **matches**.
- Other checks: TC-8022 is Open, not Done or Closed, so it is still actionable. It carries the
  CVE label. Its only link is the `Related` link to the originating CVE in the other stream. No
  `Depend` link to TC-8021 exists yet, so the link step is not redundant.
- The summary "bump tokio to 1.42.0" matches the fix threshold of 1.42.0, so the task covers
  this CVE's remediation.

### 3. Matching preemptive task found: reconciliation actions

Each action is proposed to the engineer and needs confirmation. None was executed in this eval.

**a. Link (Depend)**, which is standard remediation linkage:
```
jira.create_link(
  inwardIssue: "TC-8021",
  outwardIssue: "TC-8022",
  type: "Depend"
)
```

**b. Remove the `security-preemptive` label** from TC-8022 and keep every other label:
```
current_labels = ["ai-generated-jira", "Security", "CVE-2026-55123", "security-preemptive"]
updated_labels = ["ai-generated-jira", "Security", "CVE-2026-55123"]
jira.edit_issue("TC-8022", fields={ "labels": ["ai-generated-jira", "Security", "CVE-2026-55123"] })
```

The existing `Related` link TC-8022 -> TC-8020 is **kept**. It still records which cross-stream
triage created the task.

**c. Message to the engineer:**
```
Existing preemptive remediation task TC-8022 found for this CVE and
stream. Created from cross-stream analysis of TC-8020
(linked via "Related").

Actions taken:
- Linked TC-8021 → TC-8022 with "Depend"
- Removed "security-preemptive" label from TC-8022

The preemptive task is now a standard remediation task for this CVE Jira.
Skipping new remediation task creation in Step 8.
```

**d. Record the reconciliation:** stream **2.1.x is marked "remediation exists (TC-8022)"**, so
Step 8 creates no new remediation task for it.

### 4. Not applicable

The "no matching task" path does not apply.
