# Step 1 – Data Extraction: TC-8020

Mode: interactive (simulated; `FULLSEND_OUTPUT_DIR` not set). No Jira/Git/web calls were made, as the eval instructions require. All data comes from the provided mock files.

## Step 0 – Configuration (from claude-md-security-config.md)

| Item | Value |
|------|-------|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Component label pattern | `pscomponent:` |
| VEX Justification field | customfield_12345 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Version Streams | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |
| Source Repositories | rhtpa-backend (no Deployment Context column, so it defaults to `upstream`) |
| Upstream Affected Component / PS Component / Stream fields | Not in the Security Configuration. The issue carries customfield_10632/10669/10832 values, but Steps 4.3 and 7 are configuration-gated, so they are skipped. |
| Embargo policy URL | Not configured, so Step 1.7 is skipped |
| ProdSec contact / account ID | Not configured, so @mentions are omitted |

## Step 0.3 – Matrix staleness

`<!-- Last-Updated: 2026-06-28T10:00:00Z -->` is about 156 days older than today (2026-12-01), which is past the 14-day threshold. **Warning:** the matrix may not reflect recent releases. An engineer would choose Refresh / Proceed / Stop here. For this eval we proceed with the current matrix.

## Step 0.8 – Assign and transition (proposed, not executed)

- Assign TC-8020 to the current user (currently Unassigned).
- Transition New -> Assigned (transition ID discovered at runtime).

## Extracted CVE data

| Field | Value |
|-------|-------|
| Issue key | TC-8020 |
| Summary | CVE-2026-55123 tokio - Use-after-free in task abort [rhtpa-2.2] |
| Status | New |
| CVE ID | CVE-2026-55123 (label and summary) |
| Affected component | `pscomponent:org/rhtpa-server` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` |
| Affects Versions (Jira) | RHTPA 2.2.0, RHTPA 2.2.1 |
| Vulnerable library | tokio |
| Ecosystem | Cargo (Rust crate), a source dependency |
| Affected version range | < 1.42.0 ("versions before 1.42.0") |
| Fixed version | 1.42.0 |
| CVSS / Severity | 8.1 (High) |
| Upstream fix PR | https://github.com/tokio-rs/tokio/pull/7001 |
| Advisory URL | https://github.com/advisories/GHSA-2026-tk91-v5pp (also RUSTSEC-2026-0088) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-55123 |
| Due date | 2026-08-15 (already past) |
| Upstream Affected Component (customfield_10632) | tokio |
| PS Component (customfield_10669) | pscomponent:org/rhtpa-server |
| Stream (customfield_10832) | rhtpa-2.2 |
| Existing links | none |
| Existing comments | none |
| Deployment context | upstream (default; Source Repositories has no Deployment Context column) |

## Stream scope resolution

- The suffix `[rhtpa-2.2]` maps to configured stream **2.2.x** (Konflux repo `git.example.com/rhtpa/rhtpa-release.0.4.z`).
- The issue is **SCOPED** to 2.2.x. Steps 3 and 4 are limited to 2.2.x. Case A (cross-stream) applies.

## Step 1.5 – External enrichment

The MITRE and OSV queries were not executed (no external calls in this eval). We fall back to the Jira description: fix threshold 1.42.0.
> External CVE databases unavailable — using Jira description data only. Fix threshold confidence is reduced.

## Step 1.7 – Embargo check

CVSS 8.1 is above the threshold, but no Embargo policy URL is configured, so the step is skipped silently.
