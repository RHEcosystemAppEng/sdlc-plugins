# Step 7 – Concurrent Triage Detection: TC-8020

## Prerequisite check

- Upstream Affected Component custom field: `customfield_10632` — configured (per task assumption). Step 7 runs.
- Value on TC-8020: `quinn-proto` (non-empty) → proceed with search.

## JQL search (simulated — not executed)

```
jira.search_jql(
  "project = TC AND issuetype = 10024 AND cf[10632] ~ 'quinn-proto' AND status IN ('In Progress', 'Code Review') AND key != TC-8020",
  fields: ["summary", "status", "labels", "assignee"]
)
```

## Result

One result returned:

| CVE Issue | Status | Assignee |
|-----------|--------|----------|
| TC-8019 | In Progress | engineer-b@example.com |

## Warning presented to engineer

```
⚠️ Concurrent triage detected on the same upstream component (quinn-proto):

| CVE Issue | Status      | Assignee               |
|-----------|-------------|------------------------|
| TC-8019   | In Progress | engineer-b@example.com |

Another engineer is actively triaging a related CVE. Creating remediation
tasks now may produce duplicates.

Options:
1. Wait — pause until the other triage completes, then re-run Step 4.3
   to detect any overlap
2. Skip — skip remediation task creation for this CVE
3. Proceed — create tasks anyway with a `concurrent-triage-overlap` label
   so the other engineer's Step 4.3 catches the overlap
```

## Analysis

- TC-8019 is a different Vulnerability issue on the same upstream component (quinn-proto), actively In Progress under engineer-b. If both triages reach Step 8, each would likely create quinn-proto bump/backport tasks for the same streams (e.g. 2.2.x backend `release/0.4.z` and possibly 2.1.x `release/0.3.z`), producing duplicate remediation work.
- A single bump of quinn-proto to >= 0.11.14 per stream would likely remediate both CVEs, if TC-8019's fix threshold is <= 0.11.14. This makes the overlap risk real.

## Handling of each choice

| Choice | Action |
|---|---|
| Wait | Stop execution now. Re-run triage after TC-8019 completes; Step 4.3 will then detect whether TC-8019's remediation tasks already cover quinn-proto >= 0.11.14. |
| Skip | Skip Step 8 (no remediation tasks). Post a Jira comment on TC-8020 (with Comment Footnote) saying task creation was skipped because of concurrent triage TC-8019 on quinn-proto. |
| Proceed | Add label `concurrent-triage-overlap` to TC-8020 (requires confirmation), then continue to Step 7.5 and Case A/B/C branching. |

## Status

**Execution is paused at Step 7, waiting for the engineer to choose.** The skill must not continue to Case A/B/C until the user chooses. No choice was given in this eval, so no option was picked by default and no Jira mutations were made.
