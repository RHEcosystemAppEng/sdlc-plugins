# triage-security — Discovery Mode

Invoked without an issue key, so the skill ran discovery mode.

## Step 0 – Configuration Validation

| Required section | Status | Extracted values |
|---|---|---|
| Repository Registry | Present (1 entry: rhtpa-backend) | — |
| Jira Configuration | Present | Project key: **TC**, Cloud ID: 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Code Intelligence | Present | serena_backend (rust-analyzer) |
| Security Configuration → Product Lifecycle | Present | Jira version prefix: RHTPA, Vulnerability issue type ID: **10024**, Component label pattern: `pscomponent:`, Product pages URL: https://access.example.com/product-life-cycle/rhtpa, VEX field: customfield_12345 |
| Security Configuration → Version Streams | Present | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |
| Security Configuration → Source Repositories | Present | rhtpa-backend (no Deployment Context column, so it defaults to `upstream`) |

Configuration is valid, so discovery continues.

## Queries Executed (mock results)

1. **Untriaged:** `project = TC AND issuetype = 10024 AND labels NOT IN (ai-cve-triaged) ORDER BY status ASC, created DESC` (maxResults 20)
2. **Triaged but still New:** `project = TC AND issuetype = 10024 AND labels IN (ai-cve-triaged) AND status = New ORDER BY created DESC` (maxResults 10)
3. **Ready for QA:** `project = TC AND issuetype = 10024 AND labels IN (ai-cve-triaged) AND status NOT IN (Closed, Verified, 'ON_QA') ORDER BY created DESC` (maxResults 20, fields include `issuelinks`)

---

## 1. Untriaged Vulnerability Issues (4)

### New

1. **TC-9001**: New, CVE-2026-40112. "h2 - HTTP/2 rapid reset vulnerability [rhtpa-2.2]". Created 2026-06-08
2. **TC-9002**: New, CVE-2026-40297. "serde_json - Stack overflow on deeply nested input [rhtpa-2.1]". Created 2026-06-07
3. **TC-9004**: New, CVE-2026-40518. "ring - Timing side-channel in RSA verification [rhtpa-2.2]". Created 2026-06-04

### In Progress

4. **TC-9003**: In Progress, CVE-2026-40455. "tokio - Race condition in task cancellation [rhtpa-2.2]". Created 2026-06-05
   - Note: this issue is already In Progress. If you select it, the skill will warn that someone may be working on it and ask whether to proceed or skip.

---

## 2. Triaged but still New (1)

These issues are flagged because they were triaged (`ai-cve-triaged`) but are still in New status. They may need follow-up or re-triage.

1. **TC-9010**: New, CVE-2026-39874. "quinn-proto - Panic on malformed QUIC frame [rhtpa-2.2]". Created 2026-05-28. **Flag: triaged but not actioned**

---

## 3. Ready for QA (1)

Triaged CVEs whose linked remediation Tasks (link type "Depend") are all Done or Closed:

| Issue | Status | CVE | Summary | Created | Remediation Tasks |
|-------|--------|-----|---------|---------|-------------------|
| TC-9020 | Modified | CVE-2026-38901 | hyper - HTTP request smuggling [rhtpa-2.2] | 2026-05-15 | TC-9021 (Done), TC-9022 (Closed) |

- **TC-9020**: Consider transitioning to ON_QA.

Candidates left out of this list (details in `ready-for-qa.md`):
- TC-9023: remediation is still in progress, because TC-9025 is In Progress.
- TC-9026: it has no Depend-linked remediation Tasks, so there is nothing to verify.

---

## 4. Release Jira Summary

No mock results were provided for the release Task query (`project = TC AND issuetype = Task AND summary ~ 'RHTPA' AND summary ~ 'CVE triage' ORDER BY created DESC`). No release progress data is available, and none has been made up.

---

**Next step:** choose an issue key to triage (for example `/sdlc-workflow:triage-security TC-9001`), or act on the Ready for QA suggestion above.
