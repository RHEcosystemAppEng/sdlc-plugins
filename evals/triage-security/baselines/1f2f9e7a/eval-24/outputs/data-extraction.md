# Triage TC-8001 — Step 1 Data Extraction

## Step 0 — Configuration (from claude-md-security-config.md)

| Setting | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification custom field | customfield_12345 |
| Upstream Affected Component field | not configured (Step 4.3 and Step 7 skipped) |
| ProdSec contact / account ID | not configured (no @mentions) |
| Embargo policy URL | not configured (Step 1.7 skipped) |
| Version Streams | 2.1.x → rhtpa-release.0.3.z; 2.2.x → rhtpa-release.0.4.z |

### Source Repositories mapping

| Repository | URL | Deployment Context |
|---|---|---|
| rhtpa-backend | https://github.com/rhtpa/rhtpa-backend | `upstream` (defaulted — Deployment Context column absent) |

Note: The Source Repositories table has no Deployment Context column. Per Step 0
backward compatibility, the repository is recorded with the default `upstream`
context. Per `remediation-templates.md` (Coordination Guidance), when the column is
absent the `### Coordination Guidance` subsection is **omitted** from the
remediation task descriptions.

## Step 0.3 — Matrix staleness

The matrix shows `Last-Updated: 2026-06-28T10:00:00Z`. That is 156 days before
today (2026-12-01), past the 14-day threshold. In an interactive run the skill would
warn here and offer Refresh / Proceed / Stop. For this eval the matrix was used
as-is ("Proceed anyway").

## Step 1 — Extracted CVE data

| Field | Value |
|---|---|
| Issue key | TC-8001 |
| Status | New (full triage path) |
| CVE ID | CVE-2026-31812 |
| Affected component | `pscomponent:org/rhtpa-server` |
| Affected repository | rhtpa-backend (backend) |
| Deployment context | upstream (default, column absent) |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` |
| Issue stream scope | **2.2.x** (scoped) |
| Affects Versions (Jira field) | RHTPA 2.0.0 (incorrect, no 2.0.x stream exists) |
| Vulnerable library | quinn-proto |
| Ecosystem | Cargo (source dependency, so 2 tasks per stream) |
| Affected version range | < 0.11.14 ("versions before 0.11.14") |
| Fixed version | 0.11.14 |
| CVSS / severity | 7.5 (High) |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 |
| Additional reference | https://rustsec.org/advisories/RUSTSEC-2026-0042.html |
| Due date | 2026-07-15 |
| Assignee | Unassigned |
| Existing comments | None |

## Step 1.5 — External enrichment

MITRE and OSV were not queried because external calls are disabled for this eval.
The Jira description threshold (< 0.11.14, fixed in 0.11.14) is used, at reduced
confidence.

## Step 1.7 — Embargo check

Skipped because no Embargo policy URL is configured.

## Step 2 — Version Impact (simulated lock file data from security-matrix-mock.md)

Version Impact for CVE-2026-31812 (quinn-proto < 0.11.14):

| Stream | Version | Backend tag | quinn-proto | Affected? | Notes |
|---|---|---|---|---|---|
| 2.1.x | 2.1.0 | v0.3.8 | 0.11.9 | YES | outside issue scope |
| 2.1.x | 2.1.1 | v0.3.12 | 0.11.9 | YES | outside issue scope |
| 2.2.x | 2.2.0 | v0.4.5 | 0.11.9 | YES | |
| 2.2.x | 2.2.1 | v0.4.8 | 0.11.12 | YES | |
| 2.2.x | 2.2.2 | v0.4.8 | — | YES | same as 2.2.1 (backend retag) |
| 2.2.x | 2.2.3 | v0.4.11 | 0.11.14 | NO | |
| 2.2.x | 2.2.4 | v0.4.12 | 0.11.14 | NO | |

Development stream: there is no Jira version data in the eval inputs, so no
development stream was identified.

Dependency chain: the mock data does not include Cargo.toml or manifest evidence, so
the chain could not be traced and direct/transitive status is undetermined. quinn-proto
is normally pulled in transitively (for example `quinn → quinn-proto`). Both
remediation approaches are kept in the task descriptions.

Upstream fix status (inferred from the latest pinned tags; HEAD of the upstream
branches was not inspected):

| Stream | Ecosystem | Upstream Branch | Latest known version | Fixed? |
|---|---|---|---|---|
| 2.1.x | Cargo | release/0.3.z | 0.11.9 (v0.3.12) | NO, backport required |
| 2.2.x | Cargo | release/0.4.z | 0.11.14 (v0.4.11 / v0.4.12) | YES, already shipped in 2.2.3 and later |

## Step 3 — Affects Versions correction (scoped to 2.2.x)

`Current: [RHTPA 2.0.0] → Proposed: [RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]`

## Remediation decision summary

- Scoped issue (2.2.x), and the other stream 2.1.x is also affected. This is **Case A**
  (cross-stream comment plus preemptive tasks for 2.1.x, assuming Step 4 finds no
  sibling 2.1.x CVE Jira) **plus Case B** for 2.2.x.
- 2.2.x uses the dependency bump variant (fix is on release/0.4.z) plus downstream
  propagation.
- 2.1.x uses the preemptive upstream backport plus downstream propagation.
- Coordination guidance is omitted because the Deployment Context column is absent.
