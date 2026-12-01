# TC-8050 — Step 1: Data Extraction

Mode: interactive (FULLSEND_OUTPUT_DIR not set). Eval run, so no Jira MCP calls, `git show`, or WebFetch were made. All data comes from the fixture files.

## Step 0 — Configuration Validation

| Item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification custom field | customfield_12345 |
| Upstream Affected Component field | not configured, so Step 4.3 and Step 7 are skipped |
| Embargo policy URL | not configured, so Step 1.7 is skipped |
| Version Streams | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |
| Source Repositories | rhtpa-backend (https://github.com/rhtpa/rhtpa-backend). There is no Deployment Context column, so the default is `upstream`. Coordination guidance is omitted for backward compatibility. |

All required sections are present: Repository Registry, Jira Configuration, Code Intelligence, and Security Configuration.

## Step 0.3 — Matrix Staleness Check

> WARNING: The security matrix for streams **2.1.x** and **2.2.x** was last updated on 2026-06-28 (156 days ago, against a 14-day threshold). It may not reflect recent releases.
> Options: 1. Refresh now, 2. Proceed anyway, 3. Stop.

Eval decision: **Proceed anyway** with the current mock matrix.

## Step 0.8 — Assign and Transition (proposed, not executed)

- Assign TC-8050 to the current user.
- Transition from New to Assigned. The transition ID is discovered at runtime with `get_transitions`.

## Extracted CVE Data

| Field | Value |
|---|---|
| Issue key | TC-8050 |
| Status | New, so the full triage path applies |
| CVE ID | CVE-2026-99001 (from the label and the summary) |
| Affected component | `pscomponent:org/rhtpa-server`, mapped to repository rhtpa-backend (Ecosystem Mappings repo `backend`) |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` |
| Affects Versions (Jira field) | RHTPA 2.2.0 |
| Vulnerable library | criterion (Rust crate) |
| Affected version range | < 0.5.2 ("versions before 0.5.2") |
| Fixed version | 0.5.2 |
| CVSS / severity | 5.3 (Medium) |
| Vulnerability summary | Path traversal in benchmark output. Crafted benchmark names that contain path separators can write output files to arbitrary paths. |
| Upstream fix PR | none in remote links |
| Advisory URL (GHSA) | none in remote links |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-99001 |
| Due date | 2026-08-01 |
| Assignee | Unassigned |
| Existing comments | none |
| Reporter | not present in fixture. The account ID for the post-triage @mention would come from the live `get_issue` response. |

All critical fields (CVE ID, library, and affected range) parsed successfully.

## Stream Scope Resolution

| Suffix | Mapped stream | Konflux release repo | Scope |
|---|---|---|---|
| `[rhtpa-2.2]` | **2.2.x** | git.example.com/rhtpa/rhtpa-release.0.4.z | **Scoped**: Steps 3 and 4 apply to 2.2.x only. Other streams are handled through Case A. |

## Ecosystem Detection

| Item | Value |
|---|---|
| Ecosystem | **Cargo** (criterion is a Rust crate, and the component is the Rust backend) |
| Category | Source dependency. Two remediation tasks per stream. |
| Lock file / check command | `Cargo.lock` / `git show <tag>:Cargo.lock \| grep -A2 'name = "criterion"'` |
| Upstream branch (2.2.x) | `release/0.4.z` |

## Deployment Context

rhtpa-backend has no Deployment Context column, so it defaults to `upstream`. Because the column is absent, the Coordination Guidance subsection is omitted from task descriptions, as remediation-templates.md specifies.

## Step 1.5 — External CVE Data Enrichment

The MITRE (`cveawg.mitre.org/api/cve/CVE-2026-99001`) and OSV.dev (`api.osv.dev/v1/vulns/CVE-2026-99001`) queries were not executed because external calls are disabled for this eval. Both are treated as unavailable:

> WARNING: External CVE databases unavailable. Using Jira description data only. Fix threshold confidence is reduced.

Fix threshold used for Step 2.3: **criterion < 0.5.2 is affected, and 0.5.2 is fixed.**

## Step 1.7 — Embargo Check

Skipped. No Embargo policy URL is configured, and CVSS 5.3 (Medium) is below the 7.0 threshold anyway.
