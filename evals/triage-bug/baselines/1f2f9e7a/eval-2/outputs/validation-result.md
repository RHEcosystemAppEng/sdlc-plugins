# Triage Bug Validation Result — ACME-501

## Outcome

**Execution stopped at Step 1 (Fetch Bug → Parse bug description).** The Bug
description is missing required template sections, so no investigation, root
cause comment, Affects Version update, Task creation, linking, or digest was
performed.

Message to the user:

> "Bug ACME-501 is missing required sections: Steps to Reproduce, Expected Result,
> Environment / Version. The bug description does not follow the template at
> docs/templates/bug-template.md."

## Step 0 – Validate Project Configuration (passed)

From `claude-md-bug-config.md` under `# Project Configuration`:

| Section | Status | Extracted values |
|---|---|---|
| Repository Registry | Present (1 entry) | acme-backend, Serena `serena_backend`, `/home/dev/repos/acme-backend` |
| Jira Configuration | Present | Project key `ACME`, Cloud ID `mock-cloud-id-for-eval` |
| Code Intelligence | Present | (states no Serena servers configured) |
| Bug Configuration | Present | Bug issue type ID `10020`, Bug template path `docs/templates/bug-template.md`, Bug-to-Task link type `Blocks` |

Step 0.5 (Jira access) — not exercised; per eval instructions, the issue was read
from `bug-issue-missing-sections.md` instead of calling Jira MCP.

## Step 1 – Fetch Bug

### Issue type validation (passed)

- Issue `issuetype.id` = `10020` (Bug)
- Configured Bug issue type ID = `10020`
- Match — proceed to description parsing.

### Bug description parsing (FAILED)

The template (`bug-template-mock.md`, standing in for
`docs/templates/bug-template.md`) defines these heading formats:

| Skill-required section | Template heading | Found in ACME-501? |
|---|---|---|
| Description | `### **Issue Description**` | Yes |
| Steps to Reproduce | `### **Steps to Reproduce**` | **No — missing** |
| Expected Result | `### **Expected Result**` | **No — missing** |
| Actual Result | `### **Actual Result**` | Yes |
| Environment / Version | `### **Environment / Version**` | **No — missing** |

Optional sections:

| Section | Template heading | Found? |
|---|---|---|
| Root Cause | `### **Root Cause**` | No (optional — fine) |
| Suggested Fix | `### **Suggested Fix**` | No (optional — fine) |

Other headings present in the description: `### **Attachments**` (content:
"None."). The mock template also lists Attachments as a required row; it is
present, so it would not add to the missing list either way.

Extracted content for the sections that were present:

- **Description**: "The API gateway returns HTTP 500 when receiving a malformed
  JSON payload instead of returning a 400 Bad Request with a descriptive error
  message."
- **Actual Result**: "HTTP 500 Internal Server Error with a stack trace in the
  response body."

**Missing required sections (3):**
1. Steps to Reproduce
2. Expected Result
3. Environment / Version

Per the skill: "If any Required Section is missing from the Bug description,
list the missing sections and inform the user ... **Stop execution
immediately.** Do not attempt to investigate an incomplete bug report."

The skill did not try to guess or fill in the missing sections (for example, it
did not infer "400 Bad Request" from the Description and use it as the Expected
Result), because Important Rules say: "If the Bug description is incomplete
(missing required sections), stop and inform the user — do not attempt to
investigate without structured input."

## Steps Not Executed

| Step | Status |
|---|---|
| 1 – Extract metadata | Not reached (stopped at parsing) |
| 2 – Reproduce/Trace | Skipped |
| 3 – Codebase Investigation | Skipped |
| 4 – Root Cause Analysis / comment | Skipped — no Jira comment posted |
| 4.5 – Affects Version Resolution | Skipped |
| 5 / 5b / 5c – Task creation, link, digest | Skipped — no Task created |
| 6 – Decomposition Guard | Skipped |
| 7 – Report Result | Replaced by the missing-sections message above |

## Recommended Reporter Action

Update ACME-501 to add these sections using the template headings:

- `### **Steps to Reproduce**` — e.g., the exact request (endpoint, method,
  malformed payload) that triggers the 500
- `### **Expected Result**` — e.g., HTTP 400 Bad Request with a descriptive error
  message
- `### **Environment / Version**` — api-gateway version/build and deployment
  environment

Then re-run `/triage-bug ACME-501`.
