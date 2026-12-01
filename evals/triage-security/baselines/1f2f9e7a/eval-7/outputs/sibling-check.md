# Step 4 – Duplicate, Sibling, Overlap, and Reconciliation Check: TC-8006

## Sibling search (simulated JQL)

```
project = TC AND labels = 'CVE-2026-31812' AND issuetype = 10024 AND key != TC-8006
```

Result (as given by the eval): 1 issue.

| Issue | Summary suffix | Stream | Status | Affects Versions |
|---|---|---|---|---|
| TC-8001 | [rhtpa-2.2] | 2.2.x | In Progress | RHTPA 2.2.0, RHTPA 2.2.1 |

## Classification

- Current issue TC-8006: `[rhtpa-2.1]`, stream 2.1.x
- TC-8001: `[rhtpa-2.2]`, stream 2.2.x, so it is a **different-stream sibling (companion tracker)**

## 4.1 – Same-stream duplicates

There are no same-stream siblings, so **no Duplicate closure**. TC-8006 stays open.

## 4.2 – Cross-stream coordination

### 4.2.1 – Existing-link check (idempotent linking)

Checked the `issuelinks` array on TC-8006 from the Step 1 issue data:

| Link ID | type.name | Direction | Linked key |
|---|---|---|---|
| 1990401 | Related | outward (TC-8006 → TC-8001) | TC-8001 |

Match criteria:
- `type.name == "Related"`: yes
- `outwardIssue.key == TC-8001` (sibling key): yes

A matching link already exists.

> "Related link to TC-8001 already exists — skipping"

**No `jira.create_link` call is proposed or made.** No duplicate Related link is created.

### 4.2.2 – Affects Versions overlap check

| Issue | Affects Versions (after Step 3 proposal) |
|---|---|
| TC-8006 | RHTPA 2.1.0, RHTPA 2.1.1 |
| TC-8001 | RHTPA 2.2.0, RHTPA 2.2.1 |

The two sets do not intersect, so **there is no version overlap** and nothing needs to be flagged.

Informational note: the lock file analysis shows RHTPA 2.2.2 is also affected, because it is a retag of 2.2.1 with quinn-proto 0.11.12. TC-8001 does not list it. That version belongs to TC-8001's scope, so TC-8006 makes no change. It can be mentioned in the Case A cross-stream comment so TC-8001's triage picks it up.

### 4.2.3 – Sibling landscape

```
CVE-2026-31812 companion issues:

| Issue     | Stream | Status      | Affects Versions                 | Link to TC-8006          |
|-----------|--------|-------------|----------------------------------|--------------------------|
| TC-8006 ← | 2.1.x  | New         | RHTPA 2.1.0 (proposed + 2.1.1)   | (current issue)          |
| TC-8001   | 2.2.x  | In Progress | RHTPA 2.2.0, RHTPA 2.2.1         | Related (pre-existing)   |
```

## 4.3 – Cross-CVE overlap detection

**Skipped.** The Upstream Affected Component, PS Component, and Stream custom fields are not configured in Security Configuration.

## 4.4 – Preemptive task reconciliation

Simulated search: `project = TC AND issuetype = Task AND labels = 'security-preemptive' AND labels = 'CVE-2026-31812'`, filtered to `(rhtpa-2.1)`. The eval provides no preemptive task data, so the assumption is **no matching preemptive task**. Proceed to Step 5. Step 8 is not suppressed by reconciliation.

## Step 4 mutations summary

| Proposed mutation | Status |
|---|---|
| Create Related link TC-8006 ↔ TC-8001 | **Skipped** because the link already exists (ID 1990401) |
| Close as Duplicate | Not applicable because the sibling is in a different stream |
| Version overlap flag | Not applicable because there is no overlap |
| Cross-CVE links/comment | Not applicable because Step 4.3 was skipped |
| Preemptive task Depend link / label removal | Not applicable because there is no preemptive task |
