# Step 1 – Data Extraction: TC-8010

Source: mock issue `vuln-issue-overlap-covered.md` (simulated `jira.get_issue(TC-8010, fields=["*all"])` and `jira.get_issue_remote_links(TC-8010)`). No live Jira calls were made.

## Pre-steps (Step 0 – 0.8)

| Step | Result |
|------|--------|
| 0 – Validate Configuration | Pass. Repository Registry, Jira Configuration (Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`), Code Intelligence, and Security Configuration (Product Lifecycle, Version Streams, Source Repositories) are present. Jira version prefix `RHTPA`, Vulnerability issue type ID `10024`, Component label pattern `pscomponent:`, VEX field `customfield_12345`. |
| 0 – Optional fields | Upstream Affected Component / PS Component / Stream custom fields are **not** listed in the mock CLAUDE.md Security Configuration. The task context states they are `customfield_10632`, `customfield_10669`, `customfield_10832` (and the issue carries values for all three). For this eval those IDs are taken from the task context, so Step 4.3 runs. In a real run, add them to Security Configuration, because otherwise Step 4.3 is skipped. ProdSec contact and account ID: not configured, so no @mention is added. Embargo policy URL: not configured. |
| 0.3 – Matrix Staleness | `Last-Updated: 2026-06-28T10:00:00Z` is 156 days old (today is 2026-12-01), past the 14-day threshold. **Staleness warning.** The engineer would choose Refresh / Proceed / Stop. For this eval: Proceed anyway. |
| 0.5 – Jira Access | Simulated. No MCP or REST calls. |
| 0.6 – Fullsend Mode | `FULLSEND_OUTPUT_DIR` absent, so interactive mode. |
| 0.7 – Trusted Input | Skipped (interactive mode). |
| 0.8 – Assign / Transition | Proposed: assign TC-8010 to the current user and transition New → Assigned. Not executed. |

## Extracted CVE Data

| Field | Value |
|-------|-------|
| Issue key | TC-8010 |
| Status | New (full triage path) |
| CVE ID | CVE-2026-44492 (label + summary) |
| Summary | CVE-2026-44492 axios - Server-Side Request Forgery via crafted URL [rhtpa-2.2] |
| Affected component | `pscomponent:org/rhtpa-ui` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` |
| Affects Versions (Jira) | RHTPA 2.2.0 |
| Vulnerable library | axios |
| Affected version range | < 1.8.2 ("versions before 1.8.2") |
| Fixed version (fix threshold) | **1.8.2** |
| CVSS / severity | 8.1 (High) |
| Upstream fix PR | None in remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-ax91-r7pp |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-44492 |
| Due date | 2026-08-01 (already past) |
| Assignee | Unassigned |
| Existing links | None |
| Existing comments | None |
| customfield_10632 (Upstream Affected Component) | axios |
| customfield_10669 (PS Component) | pscomponent:org/rhtpa-ui |
| customfield_10832 (Stream) | rhtpa-2.2 |

All critical fields (CVE ID, library, affected range) were parsed.

## Stream Scope Resolution

- Suffix `[rhtpa-2.2]` maps to the configured Version Stream **2.2.x** (`git.example.com/rhtpa/rhtpa-release.0.4.z`).
- Issue is **scoped** to stream 2.2.x.

## Ecosystem Detection

- axios is an **npm** package, which the classification table treats as a source dependency (2 tasks per stream when remediation is needed).
- **Gap:** the 2.2.x (and 2.1.x) `security-matrix.md` Ecosystem Mappings list only Cargo (backend) and RPM. There is no npm or `rhtpa-ui` row, and `rhtpa-ui` is not in Source Repositories. Under the skill's rule, automated lock-file version impact analysis for npm is **unsupported**: "Unsupported ecosystem: npm is not yet supported for automated triage. Manual assessment is required." The mock data also has no axios lock-file data.
- Deployment context: `rhtpa-ui` is not in Source Repositories, so it defaults to `upstream`.

## Step 1.5 – External CVE Data Enrichment

MITRE and OSV.dev were not queried (the eval forbids external calls), so they count as unavailable.
> "External CVE databases unavailable — using Jira description data only. Fix threshold confidence is reduced."

Fix threshold used: **1.8.2** (Jira description; it matches the task-provided threshold).

## Step 1.7 – Embargo Check

Skipped. No Embargo policy URL is configured. CVSS 8.1 would otherwise trigger the gate.

## Step 2 – Version Impact Analysis (summary)

There is no npm Ecosystem Mapping and no axios lock-file evidence, so no version-impact verdict can be produced without fabricating data. Version impact for 2.2.x stays **unverified, manual assessment required**. PSIRT's Affects Versions (RHTPA 2.2.0) is left unchanged (Step 3: no evidence-backed correction). That evidence would only matter if the overlap check found no coverage. See `overlap-check.md` and `triage-outcome.md`.
