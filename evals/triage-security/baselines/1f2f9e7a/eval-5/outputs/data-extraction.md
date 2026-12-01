# Step 1 – Data Extraction: TC-8005

Mode: interactive (FULLSEND_OUTPUT_DIR absent). Eval run: Jira data comes from the
mock issue file (`vuln-issue-rpm.md`), not a live `jira.get_issue` call.

## Step 0 – Configuration validation

| Section | Status | Values extracted |
|---|---|---|
| Repository Registry | Present | rhtpa-backend |
| Jira Configuration | Present | Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432` |
| Code Intelligence | Present | serena_backend |
| Security Configuration / Product Lifecycle | Present | Jira version prefix `RHTPA`, Vulnerability issue type ID `10024`, Component label pattern `pscomponent:`, Product pages URL `https://access.example.com/product-life-cycle/rhtpa`, VEX Justification field `customfield_12345` |
| Version Streams | Present | 2.1.x → `rhtpa-release.0.3.z`, 2.2.x → `rhtpa-release.0.4.z` |
| Source Repositories | Present | rhtpa-backend (no Deployment Context column, so it defaults to `upstream`) |

Optional fields that are not configured, so their steps are skipped: Upstream Affected
Component field (skips Steps 4.3 and 7), PS Component field, Stream field, ProdSec
contact email, ProdSec Jira account ID (no @mention), and Embargo policy URL (skips Step 1.7).

## Step 0.3 – Matrix staleness check

The matrix has `Last-Updated: 2026-06-28T10:00:00Z`. Today is 2026-12-01, so the matrix
is 156 days old, past the 14-day threshold.

> Security matrix for stream **2.2.x** (and 2.1.x) was last updated on 2026-06-28
> (156 days ago). The matrix may not reflect recent releases.
> Options: 1. Refresh now, 2. Proceed anyway, 3. Stop.

Eval assumption: the engineer chose **Proceed anyway**. Releases after 2.2.4 (if
any) are not in this analysis.

## Extracted CVE data

| Field | Value |
|-------|-------|
| Issue key | TC-8005 |
| Status | New (full triage path) |
| CVE ID | CVE-2026-40215 (from label and summary) |
| Affected component | `pscomponent:org/rhtpa-server` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` (summary suffix) |
| Affects Versions (Jira field) | RHTPA 2.0.0 |
| Vulnerable library | openssl-libs (RPM) |
| Affected version range | versions before 3.0.7-28.el9_4 (`< 3.0.7-28.el9_4`) |
| Fixed version | 3.0.7-28.el9_4 |
| Severity | CVSS 7.1 (High) |
| Vulnerable code path | `X509_verify_cert()`: SAN extension length field not bounds-checked, which causes a buffer over-read |
| Upstream fix PR | None (no GitHub PR in remote links) |
| Advisory URL | https://access.redhat.com/errata/RHSA-2026:4021 |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-40215 |
| Due date | 2026-08-15 (already past as of 2026-12-01) |
| Assignee | Unassigned (Step 0.8 would assign to the current user and transition to Assigned) |
| Existing comments | None |

## Stream scope resolution

| Item | Value |
|---|---|
| Summary suffix | `[rhtpa-2.2]` |
| Mapped stream | **2.2.x** (Konflux release repo `git.example.com/rhtpa/rhtpa-release.0.4.z`) |
| Scope | **Scoped**. Steps 3–8 cover only the 2.2.x stream. Other affected streams go through Case A (cross-stream). |

## Ecosystem detection

| Item | Value |
|---|---|
| Ecosystem | **RPM** (system package in a container image) |
| Category | System package, so **1 remediation task per stream** (Konflux release repo fix) |
| Listed in Ecosystem Mappings? | Yes. RPM uses lock file `rpms.lock.yaml`, check command `git show <tag>:rpms.lock.yaml` |
| Investigation method | Lock file (`rpms.lock.yaml`) plus optional SBOM verification |

## Deployment context

The component `org/rhtpa-server` is built from rhtpa-backend. The Source Repositories
table has no Deployment Context column, so the context defaults to `upstream`. Because
the column is absent, Coordination Guidance is omitted from the remediation task.

## Step 1.5 – External CVE data enrichment

No MITRE CVE API or OSV.dev calls were made (eval constraint: no external tools), so
both sources count as unavailable.

> ⚠ External CVE databases unavailable — using Jira description data only.
> Fix threshold confidence is reduced.

| Source | Affected range | Fixed version |
|---|---|---|
| Jira description | < 3.0.7-28.el9_4 | 3.0.7-28.el9_4 |
| MITRE CVE API | unavailable | — |
| OSV.dev | unavailable | — |

**Fix threshold used for Step 2: `3.0.7-28.el9_4`.**

## Step 1.7 – Embargo check

Skipped. No Embargo policy URL is configured. CVSS 7.1 would otherwise meet the
threshold of 7.0 or higher.
