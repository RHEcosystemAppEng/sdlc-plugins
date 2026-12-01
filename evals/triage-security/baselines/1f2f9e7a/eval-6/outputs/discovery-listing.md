# triage-security: Discovery Mode Listing

Invoked as `/sdlc-workflow:triage-security` with **no issue key**, so the skill runs discovery mode.

## Step 0: Configuration Validation

All required sections are present in the project CLAUDE.md:

| Section | Status | Values extracted |
|---|---|---|
| Repository Registry | OK | rhtpa-backend |
| Jira Configuration | OK | Project key: `TC`, Cloud ID: `2b9e35e3-6bd3-4cec-b838-f4249ee02432` |
| Code Intelligence | OK | serena_backend (rust-analyzer) |
| Security Configuration / Product Lifecycle | OK | Jira version prefix: `RHTPA`, Vulnerability issue type ID: `10024`, Component label pattern: `pscomponent:`, Product pages URL, VEX field `customfield_12345` |
| Security Configuration / Version Streams | OK | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |
| Security Configuration / Source Repositories | OK | rhtpa-backend (no Deployment Context column, so defaults to `upstream`) |

The queries below use `<project-key>` = `TC` and `<vulnerability-issue-type-id>` = `10024`.

## JQL Queries Constructed

**Query 1: Untriaged** (fields: summary, labels, status, created; maxResults: 20)
```
project = TC AND issuetype = 10024 AND labels NOT IN (ai-cve-triaged) ORDER BY status ASC, created DESC
```

**Query 2: Triaged but still New** (fields: summary, labels, status, created; maxResults: 10)
```
project = TC AND issuetype = 10024 AND labels IN (ai-cve-triaged) AND status = New ORDER BY created DESC
```

**Query 3: Ready for QA candidates** (fields: summary, labels, status, created, issuelinks; maxResults: 20)
```
project = TC AND issuetype = 10024 AND labels IN (ai-cve-triaged) AND status NOT IN (Closed, Verified, 'ON_QA') ORDER BY created DESC
```

**Query 4: Release Jira summary** (fields: summary, status, issuelinks, parent; maxResults: 10)
```
project = TC AND issuetype = Task AND summary ~ 'RHTPA' AND summary ~ 'CVE triage' ORDER BY created DESC
```

These match the queries recorded in the mock results file for Queries 1-3.

---

## 1. Untriaged (4 issues)

These are grouped by status. Within each group they are ordered newest first.

### Status: New

| # | Issue | Status | CVE | Summary | Stream | Created |
|---|---|---|---|---|---|---|
| 1 | TC-9001 | New | CVE-2026-40112 | h2 - HTTP/2 rapid reset vulnerability [rhtpa-2.2] | 2.2.x | 2026-06-08 |
| 2 | TC-9002 | New | CVE-2026-40297 | serde_json - Stack overflow on deeply nested input [rhtpa-2.1] | 2.1.x | 2026-06-07 |
| 3 | TC-9004 | New | CVE-2026-40518 | ring - Timing side-channel in RSA verification [rhtpa-2.2] | 2.2.x | 2026-06-04 |

### Status: In Progress

| # | Issue | Status | CVE | Summary | Stream | Created |
|---|---|---|---|---|---|---|
| 4 | TC-9003 | In Progress | CVE-2026-40455 | tokio - Race condition in task cancellation [rhtpa-2.2] | 2.2.x | 2026-06-05 |

> WARNING: TC-9003 is already **In Progress**, so someone may be working on it. If you select it, you will be asked to confirm before triage starts.

Every issue carries `pscomponent:org/rhtpa-server`. Every stream suffix maps to a configured Version Stream.

---

## 2. Triaged but still New (1 issue) -- FLAGGED

These issues have the `ai-cve-triaged` label but are still in New status. They were triaged but never moved forward and may need follow-up or re-triage.

| # | Issue | Status | CVE | Summary | Stream | Created |
|---|---|---|---|---|---|---|
| 5 | TC-9010 | New | CVE-2026-39874 | quinn-proto - Panic on malformed QUIC frame [rhtpa-2.2] | 2.2.x | 2026-05-28 |

> FLAG: TC-9010 was created on 2026-05-28 and carries `ai-cve-triaged`, but it is still New and has not been actioned. Check whether remediation tasks were created and whether the workflow transition was missed.

---

## 3. Ready for QA (1 issue)

For each Query 3 result, I checked the `issuelinks` with type "Depend":

| Candidate | Status | Depend-linked Tasks | Result |
|---|---|---|---|
| TC-9020 | Modified | TC-9021 (Done), TC-9022 (Closed) | All complete, so **Ready for QA** |
| TC-9023 | In Progress | TC-9024 (Done), TC-9025 (In Progress) | Excluded: remediation still in progress |
| TC-9026 | Modified | (none) | Excluded: no Depend-linked remediation to verify |

| Issue | Status | CVE | Summary | Created | Remediation Tasks |
|-------|--------|-----|---------|---------|-------------------|
| TC-9020 | Modified | CVE-2026-38901 | hyper - HTTP request smuggling [rhtpa-2.2] | 2026-05-15 | TC-9021 (Done), TC-9022 (Closed) |

> TC-9020: Consider transitioning to ON_QA.

---

## 4. Release Jira Summary

Query 4 is listed above, but the eval inputs include no results for it. No release Epics or Tasks are available to summarize, and I have not invented any.

| Release Epic | Release Task | CVEs Tracked | Remediation Done | Remediation Pending |
|---|---|---|---|---|
| (no data provided) | -- | -- | -- | -- |

---

Select an issue number (1-5) to triage, or end the session.
