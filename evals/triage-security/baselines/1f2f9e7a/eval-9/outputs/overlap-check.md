# Step 4.3 – Cross-CVE Overlap Detection: TC-8011

## Prerequisites

| Requirement | Status |
|---|---|
| Upstream Affected Component field | customfield_10632, populated with `webpack` |
| PS Component field | customfield_10669, populated with `pscomponent:org/rhtpa-ui` |
| Stream field | customfield_10832, populated with `rhtpa-2.2` |

Note: the mock CLAUDE.md Security Configuration does not list these three fields. The eval task supplies them, so Step 4.3 runs. In a real project they should be added to Security Configuration. Otherwise Step 4.3, Step 7, and Step 7.5.3 are skipped.

Steps 4.1/4.2: no same-CVE siblings were provided (`labels = 'CVE-2026-45678'`), so the check moves on to 4.3.

## 4.3.1 – Extract the Upstream Affected Component

`customfield_10632` = **webpack**

## 4.3.2 – Search for Related CVE Jiras (simulated)

```
jira.search_jql(
  "project = TC AND issuetype = 10024 AND cf[10632] ~ 'webpack' AND key != TC-8011",
  fields: ["summary", "status", "labels", "issuelinks", "customfield_10632", "customfield_10669", "customfield_10832"]
)
```

Result: **TC-8012** (CVE-2026-43210, webpack - ReDoS in chunk name validation [rhtpa-2.2]), status Closed (Done).

## 4.3.3 – Filter by PS Component and Stream

| Field | TC-8011 (current) | TC-8012 | Match |
|---|---|---|---|
| customfield_10669 (PS Component) | pscomponent:org/rhtpa-ui | pscomponent:org/rhtpa-ui | Yes |
| customfield_10832 (Stream) | rhtpa-2.2 | rhtpa-2.2 | Yes |

TC-8012 is relevant.

## 4.3.4 – Traverse Issue Links

TC-8012 has a `Depend` link to **TC-8013**, a remediation Task:
- Summary: Bump webpack to 5.96.1 in rhtpa-ui [rhtpa-2.2]
- Status: Closed (Done)
- Description: "Bump webpack from 5.95.0 to 5.96.1 to resolve CVE-2026-43210. The fix requires webpack >= 5.96.0."

## 4.3.5 – Compare Remediation Coverage

- Bump target version in TC-8013: **5.96.1**
- This CVE's fix threshold (CVE-2026-45678): **5.98.0**
- Comparison: 5.96.1 < 5.98.0. The bump is **below** the threshold.

**Result: TC-8013 does NOT cover CVE-2026-45678.** After TC-8013, rhtpa-ui on rhtpa-2.2 is at webpack 5.96.1, which is still inside the vulnerable range (< 5.98.0).

## 4.3.6 – Findings Presented to the Engineer

```
Related CVE Jiras found for webpack in the same stream:

| Related CVE    | Issue   | Remediation Task | Bump Version | Covers This CVE?        |
|----------------|---------|------------------|--------------|-------------------------|
| CVE-2026-43210 | TC-8012 | TC-8013          | 5.96.1       | No (threshold: 5.98.0)  |

No existing remediation covers this CVE's fix threshold. Proceeding with
new remediation task creation.
```

(No ProdSec @mention, because no ProdSec Jira account ID is configured.)

## Actions NOT Taken (by design)

The covering-remediation branch does not apply, so none of its actions run:
- No `Related` link TC-8011 to TC-8012 is created under Step 4.3.
- No `Depend` link TC-8011 to TC-8013 is created. Linking would wrongly mark this CVE as remediated.
- No cross-CVE overlap comment is posted on TC-8011.
- No recommendation to close TC-8011.

## Downstream Implication (Step 7.5.3)

The Step 7.5.3 cross-CVE dedup matches on Upstream Affected Component (`webpack`) and falls back to library-name summary matching. That logic could wrongly treat TC-8013 as a covering task. The engineer must not dedup against TC-8013:
- Its bump (5.96.1) is below this CVE's fix threshold (5.98.0), as Step 4.3 found.
- It is already Closed (Done).

A new remediation task bumping webpack to >= 5.98.0 is still needed.

## 4.4 – Preemptive Task Reconciliation

No `security-preemptive` task labelled `CVE-2026-45678` was provided, so the check proceeds silently.
