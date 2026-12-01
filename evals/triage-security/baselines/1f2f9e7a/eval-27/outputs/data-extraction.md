# Step 1 – Data Extraction: TC-8051

## Pre-step notes

- **Step 0.6 (Fullsend mode detection):** `FULLSEND_OUTPUT_DIR` not set, so this runs in **interactive mode**. (Eval: Jira writes go to output files.)
- **Step 0 (configuration):** Security Configuration is present in the fixture CLAUDE.md (`claude-md-security-config.md`).
  - Project key: TC
  - Cloud ID: 2b9e35e3-6bd3-4cec-b838-f4249ee02432
  - Jira version prefix: RHTPA
  - Vulnerability issue type ID: 10024
  - Component label pattern: `pscomponent:`
  - VEX Justification custom field: `customfield_12345` (configured)
  - Embargo policy URL: not configured, so Step 1.7 is skipped
  - Upstream Affected Component field: not configured, so Steps 4.3 and 7 are skipped
  - Version Streams: 2.1.x (`rhtpa-release.0.3.z`), 2.2.x (`rhtpa-release.0.4.z`)
  - Source Repositories: rhtpa-backend (no Deployment Context column, so it defaults to `upstream`)
- **Step 0.3 (matrix staleness):** the matrix says `Last-Updated: 2026-06-28T10:00:00Z`. That is 156 days before today (2026-12-01) and over the 14-day threshold. Warning for the engineer: *"Security matrix for streams 2.1.x / 2.2.x was last updated on 2026-06-28 (156 days ago). The matrix may not reflect recent releases. Options: 1. Refresh now, 2. Proceed anyway, 3. Stop."* For this eval, the run assumes **Proceed anyway**.
- **Step 0.8 (assign/transition):** proposed only, not run in the eval. Assign TC-8051 to the current user and move it from New to Assigned.

## Extracted CVE Data

| Field | Value |
|-------|-------|
| Issue key | TC-8051 |
| Status | New (full triage path) |
| CVE ID | CVE-2026-99002 (from label and summary) |
| Summary | CVE-2026-99002 rustls - Certificate validation bypass [rhtpa-2.2] |
| Affected component | `pscomponent:org/rhtpa-server`, mapped to repository rhtpa-backend (`backend`) |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` |
| Affects Versions (Jira field) | RHTPA 2.2.0 |
| Vulnerable library | rustls |
| Affected version range | < 0.23.5 ("versions before 0.23.5") |
| Fixed version | 0.23.5 |
| Severity | CVSS 8.1 (High) |
| Upstream fix PR | https://github.com/rustls/rustls/pull/2100 |
| Advisory URL | none provided (no GHSA link) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-99002 |
| Due date | 2026-08-01 (already past as of 2026-12-01) |
| Assignee | Unassigned |
| Existing comments | none |
| Ecosystem | Cargo (Rust crate), a source dependency, so 2 remediation tasks per stream if remediation goes ahead |
| Deployment context | upstream (default, because the Source Repositories table has no Deployment Context column) |

## Stream Scope Resolution

| Item | Value |
|------|-------|
| Summary suffix | `[rhtpa-2.2]` |
| Mapped stream | **2.2.x** (Konflux repo `git.example.com/rhtpa/rhtpa-release.0.4.z`) |
| Scope | **Scoped**: Steps 3–8 apply only to the 2.2.x stream. Other streams are checked only for cross-stream impact (Case A). |

## Step 1.5 – External CVE Data Enrichment

The eval does not allow external calls, so MITRE (`cveawg.mitre.org`) and OSV.dev were not queried.

> External CVE databases unavailable. Using Jira description data only. Fix threshold confidence is reduced.

Fix threshold used for Step 2.3: **rustls < 0.23.5 is affected; 0.23.5 is fixed** (from the Jira description).

## Step 1.7 – Embargo Check

Skipped. No Embargo policy URL is configured in Security Configuration, even though CVSS 8.1 is above the 7.0 threshold.
