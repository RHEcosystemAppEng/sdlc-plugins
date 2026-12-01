# Ready for QA — Filtering Analysis

## Query

```
project = TC AND issuetype = 10024 AND labels IN (ai-cve-triaged)
  AND status NOT IN (Closed, Verified, 'ON_QA') ORDER BY created DESC
```
Fields: summary, labels, status, created, issuelinks. maxResults: 20.

The query returned 3 candidates: TC-9020, TC-9023 and TC-9026.

## Filtering Rules (from SKILL.md, Discovery mode, Query 3)

For each candidate, look at the `issuelinks` entries where `type.name == "Depend"`. Take the linked issue key (`outwardIssue.key` or `inwardIssue.key`) and fetch that issue's status. Then:

1. **ALL** Depend-linked remediation Tasks are Done or Closed: **include** (candidate for ON_QA).
2. **ANY** Depend-linked Task is still open: **exclude** (remediation in progress).
3. **NO** Depend-linked Tasks: **exclude** (no remediation to verify).

## Per-Issue Evaluation

### TC-9020: INCLUDED (Ready for QA)

- Summary: CVE-2026-38901 hyper - HTTP request smuggling [rhtpa-2.2]
- Status: Modified. Labels include `ai-cve-triaged`. Created 2026-05-15.

| Linked Task | Link type | Status | Completed? |
|---|---|---|---|
| TC-9021 | Depend | Done | Yes |
| TC-9022 | Depend | Closed | Yes |

- Depend links found: 2. Completed: 2. Open: 0.
- Rule 1 applies because every Depend-linked Task is Done or Closed.
- **Recommendation:** Consider transitioning to ON_QA.

### TC-9023: EXCLUDED (remediation in progress)

- Summary: CVE-2026-39102 rustls - Certificate validation bypass [rhtpa-2.1]
- Status: In Progress. Labels include `ai-cve-triaged`. Created 2026-05-10.

| Linked Task | Link type | Status | Completed? |
|---|---|---|---|
| TC-9024 | Depend | Done | Yes |
| TC-9025 | Depend | In Progress | **No** |

- Depend links found: 2. Completed: 1. Open: 1 (TC-9025).
- Rule 2 applies because one Task is still open. A partly finished set does not qualify.

### TC-9026: EXCLUDED (no remediation to verify)

- Summary: CVE-2026-39330 openssl - Buffer overflow in X.509 parsing [rhtpa-2.2]
- Status: Modified. Labels include `ai-cve-triaged`. Created 2026-05-05.
- Depend links found: 0.
- Rule 3 applies. With no Depend-linked remediation Tasks, there is no remediation work to verify. The issue does not qualify even though its status is Modified, because "all tasks complete" never counts as true when there are no tasks.

## Summary

| Issue | Status | CVE | Depend Tasks | Done/Closed | Open | Result |
|---|---|---|---|---|---|---|
| TC-9020 | Modified | CVE-2026-38901 | 2 | 2 | 0 | **Ready for QA** |
| TC-9023 | In Progress | CVE-2026-39102 | 2 | 1 | 1 (TC-9025) | Excluded: remediation in progress |
| TC-9026 | Modified | CVE-2026-39330 | 0 | 0 | 0 | Excluded: no remediation to verify |

**Ready for QA list:** TC-9020 only. Suggested action: consider transitioning TC-9020 to ON_QA.

No Jira transition was performed. Discovery mode only lists issues, and any transition would need the engineer to confirm it explicitly.
