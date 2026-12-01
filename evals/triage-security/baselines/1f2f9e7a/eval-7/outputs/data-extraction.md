# Step 1 – Data Extraction: TC-8006

Mode: **interactive** (`FULLSEND_OUTPUT_DIR` absent). Simulated: no Jira, git, or WebFetch calls were made; all data is from the provided eval input files.

## Step 0 – Configuration (from claude-md-security-config.md)

| Item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Component label pattern | `pscomponent:` |
| VEX Justification field | customfield_12345 |
| Upstream Affected Component field | not configured, so Step 4.3 and Step 7 are skipped |
| ProdSec account ID / email | not configured, so no @mentions |
| Embargo policy URL | not configured, so Step 1.7 is skipped |
| Version Streams | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |
| Source Repositories | rhtpa-backend (no Deployment Context column, defaults to `upstream`) |

All required sections are present, so validation passes.

## Step 0.3 – Matrix Staleness

`<!-- Last-Updated: 2026-06-28T10:00:00Z -->`. Today is 2026-12-01, so the matrix is **156 days old**, past the 14-day threshold.
Warning: "Security matrix for streams 2.1.x / 2.2.x was last updated on 2026-06-28 (156 days ago). The matrix may not reflect recent releases. Options: Refresh now / Proceed anyway / Stop." For this eval: **Proceed anyway**.

## Extracted Fields

| Field | Value |
|---|---|
| Issue key | TC-8006 |
| Summary | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.1] |
| Status | New (full triage path) |
| CVE ID | CVE-2026-31812 (label + summary) |
| Affected component | `pscomponent:org/rhtpa-server` |
| Product version (PSIRT-claimed) | `[rhtpa-2.1]` |
| Affects Versions (Jira) | RHTPA 2.1.0 |
| Vulnerable library | quinn-proto |
| Affected version range | < 0.11.14 ("versions before 0.11.14") |
| Fixed version | 0.11.14 |
| CVSS | 7.5 (High) |
| Upstream fix PR | none in remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 |
| Other reference | https://rustsec.org/advisories/RUSTSEC-2026-0042.html |
| Due date | 2026-07-15 |
| Assignee | Unassigned. Step 0.8 would assign it to the current user and move it New to Assigned |
| Existing comments | none |
| Existing issue links | **Related** to TC-8001 (link ID 1990401, outward TC-8006 to TC-8001) |

## Stream Scope Resolution

`[rhtpa-2.1]` maps to the configured stream **2.1.x** (rhtpa-release.0.3.z). The issue is **scoped**, so Steps 3–4 are limited to 2.1.x.

## Ecosystem

quinn-proto is a Rust crate, so the ecosystem is **Cargo** (source dependency). The lock file is `Cargo.lock` in the backend repo. Remediation is 2 tasks per stream.

## Deployment Context

The repository is rhtpa-backend. There is no Deployment Context column, so it defaults to `upstream`.

## Step 1.5 – External Enrichment (simulated)

MITRE and OSV were not queried, as the eval instructs. The Jira description threshold (< 0.11.14, fixed 0.11.14) is used. Confidence in the fix threshold is lower because no external cross-validation was done.

## Step 1.7 – Embargo

CVSS is 7.5, which meets the threshold, but no Embargo policy URL is configured, so the step is skipped silently.

## Step 2 – Version Impact (from mock lock file data)

| Stream | Version | backend tag | quinn-proto | Affected (< 0.11.14)? |
|---|---|---|---|---|
| 2.1.x | 2.1.0 | v0.3.8 | 0.11.9 | YES |
| 2.1.x | 2.1.1 | v0.3.12 | 0.11.9 | YES |
| 2.2.x | 2.2.0 | v0.4.5 | 0.11.9 | YES |
| 2.2.x | 2.2.1 | v0.4.8 | 0.11.12 | YES |
| 2.2.x | 2.2.2 | v0.4.8 (retag) | same as 2.2.1 | YES |
| 2.2.x | 2.2.3 | v0.4.11 | 0.11.14 | NO |
| 2.2.x | 2.2.4 | v0.4.12 | 0.11.14 | NO |

## Step 3 – Affects Versions Correction (scoped to 2.1.x)

Current: [RHTPA 2.1.0] → Proposed: [RHTPA 2.1.0, RHTPA 2.1.1]. PSIRT's value is correct but incomplete. The change needs engineer confirmation and a correction comment with the footnote.
