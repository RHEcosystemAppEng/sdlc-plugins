# Step 1 – Data Extraction: TC-8011

Source: mock Jira issue `vuln-issue-overlap-not-covered.md` (simulated `jira.get_issue(TC-8011, fields=["*all"])` and `jira.get_issue_remote_links(TC-8011)`). No live Jira calls were made.

## Step 0 – Configuration (from claude-md-security-config.md)

| Item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Component label pattern | `pscomponent:` |
| VEX Justification field | customfield_12345 |
| Upstream Affected Component field | customfield_10632 (supplied by the eval task; not listed in the mock CLAUDE.md) |
| PS Component field | customfield_10669 (present on the issue; not listed in the mock CLAUDE.md) |
| Stream field | customfield_10832 (present on the issue; not listed in the mock CLAUDE.md) |
| ProdSec Jira account ID | Not configured, so no @mention is added |
| Embargo policy URL | Not configured, so Step 1.7 is skipped |
| Version Streams | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |

Step 0.3 matrix staleness: the matrix `Last-Updated` is 2026-06-28T10:00:00Z. Today is 2026-12-01, so the matrix is about 156 days old. That is past the 14-day threshold. **Staleness warning raised.** In interactive mode the engineer would choose Refresh, Proceed, or Stop. For this eval, triage proceeds with the current matrix.

## Extracted CVE Data

| Field | Value |
|---|---|
| Jira key | TC-8011 |
| CVE ID | CVE-2026-45678 (from the label and the summary) |
| Summary | CVE-2026-45678 webpack - Arbitrary Code Execution via loader chain [rhtpa-2.2] |
| Status | New |
| Affected component (PS label) | `pscomponent:org/rhtpa-ui` |
| Product version (PSIRT-claimed, summary suffix) | `[rhtpa-2.2]` |
| Affects Versions (Jira field) | RHTPA 2.2.0 |
| Vulnerable library | webpack |
| Affected version range | < 5.98.0 ("versions before 5.98.0") |
| Fixed version / fix threshold | **5.98.0** |
| CVSS | 7.8 (High) |
| Upstream fix PR | None in the remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-wk55-m3rr |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-45678 |
| Due date | 2026-08-15 (already past as of 2026-12-01) |
| Existing comments | None |
| Existing issue links | None |
| customfield_10632 (Upstream Affected Component) | webpack |
| customfield_10669 (PS Component) | pscomponent:org/rhtpa-ui |
| customfield_10832 (Stream) | rhtpa-2.2 |

## Stream Scope Resolution

- The suffix `[rhtpa-2.2]` maps to the configured Version Stream **2.2.x** (rhtpa-release.0.4.z).
- The issue is **scoped** to 2.2.x. Steps 3 and 4 apply to this single stream.

## Ecosystem Detection

- webpack is an **npm** package, so it falls in the source dependency category. Remediation would be 2 tasks per stream.
- **Gap:** the 2.2.x `security-matrix.md` Ecosystem Mappings table lists only Cargo (backend) and RPM. There is no npm mapping, and no lock-file data for `rhtpa-ui`/webpack is in the mock matrix. Under the skill rules, automated version-impact analysis (Step 2) cannot run for npm. The engineer would be told: "**Unsupported ecosystem**: npm is not yet supported for automated triage. Manual assessment is required." Per-version webpack values are not invented here.

## Deployment Context

- The affected repo is `rhtpa-ui`, from `pscomponent:org/rhtpa-ui`. It is not in the Source Repositories table, so it defaults to `upstream`.

## Step 1.5 – External Enrichment

- MITRE and OSV were not queried, as the eval instructions require. The Jira description threshold (< 5.98.0, fixed in 5.98.0) is used with reduced confidence. The task statement also confirms the fix threshold is 5.98.0.

## Step 1.7 – Embargo

- CVSS is 7.8, which meets the threshold, but no Embargo policy URL is configured. The step is skipped silently.
