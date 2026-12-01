# Step 1 – Data Extraction: TC-8001

## Step 0 – Configuration validation (from claude-md-security-config-prodsec.md)

| Setting | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification custom field | customfield_12345 |
| ProdSec contact email | prodsec-team@example.com |
| ProdSec Jira account ID | 557058:prodsec-mock-account-id |
| Upstream Affected Component / PS Component / Stream fields | Not configured (Steps 4.3, 7 and 7.5.3 dedup are skipped) |
| Embargo policy URL | Not configured (Step 1.7 is skipped) |
| Version Streams | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |
| Source Repositories | rhtpa-backend (no Deployment Context column, so no coordination guidance is added) |

All required sections are present: Repository Registry, Jira Configuration, Code Intelligence and Security Configuration.

## Step 0.3 – Matrix staleness check

> **Warning:** Both security matrices (streams **2.1.x** and **2.2.x**) were last updated on 2026-06-28T10:00:00Z, which is **156 days ago** (today is 2026-12-01). That is past the 14-day threshold, so the matrices may be missing recent releases.
> Options: 1. Refresh now, 2. Proceed anyway, 3. Stop.
> *Eval simulation: proceeding with the current matrix.*

## Step 0.8 – Assign and Transition (simulated, not executed)

- Assign TC-8001 to the current user. The issue is currently unassigned.
- Transition New to Assigned, with the transition discovered dynamically.

## Extracted CVE data

| Field | Value |
|---|---|
| Issue key | TC-8001 |
| Summary | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] |
| Status | New (full triage path) |
| Reporter | psirt-analyst (account ID `557058:psirt-analyst-mock-id`) |
| CVE ID | CVE-2026-31812 (from the labels and the summary) |
| Affected component | `pscomponent:org/rhtpa-server` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]`, which maps to stream **2.2.x** |
| Affects Versions (Jira field) | RHTPA 2.0.0 |
| Vulnerable library | quinn-proto |
| Ecosystem | Cargo (Rust crate), a source dependency |
| Affected version range | < 0.11.14 ("versions before 0.11.14") |
| Fixed version | 0.11.14 |
| CVSS / Severity | 7.5 (High) |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 |
| Due date | 2026-07-15 (**already past** as of 2026-12-01) |
| Existing comments | None |
| Affected repository | rhtpa-backend (`backend` in the Ecosystem Mappings), deployment context `upstream` (default because the column is absent) |

## Stream scope resolution

- Suffix `[rhtpa-2.2]` matches the configured Version Stream **2.2.x**, so the issue is **scoped** to 2.2.x.
- Steps 3–8 apply to 2.2.x. Other affected streams are handled under Case A (cross-stream).

## Step 1.5 – External CVE data enrichment

Per the eval instructions, MITRE and OSV.dev were not queried (no external calls).
> External CVE databases unavailable: using Jira description data only. Fix threshold confidence is reduced.

Fix threshold used: **quinn-proto < 0.11.14 is affected; fixed in 0.11.14.**

## Step 1.7 – Embargo check

No Embargo policy URL is configured, so this step is skipped silently. CVSS 7.5 would otherwise have triggered the gate.
