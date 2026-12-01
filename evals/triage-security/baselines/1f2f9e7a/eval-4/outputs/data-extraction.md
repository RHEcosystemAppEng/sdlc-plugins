# TC-8004 — Step 0 / Step 1 / Step 1.5 / Step 1.7: Data Extraction

## Step 0 – Configuration Validation

All required sections are present in the project CLAUDE.md (`claude-md-security-config.md`):

| Item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification custom field | customfield_12345 |
| Upstream Affected Component field | not configured (Step 4.3 and Step 7 skipped) |
| ProdSec contact / Jira account ID | not configured (no @mentions of ProdSec) |
| Embargo policy URL | not configured (Step 1.7 skipped) |
| Version Streams | 2.1.x → `git.example.com/rhtpa/rhtpa-release.0.3.z`; 2.2.x → `git.example.com/rhtpa/rhtpa-release.0.4.z` |
| Source Repositories | rhtpa-backend → https://github.com/rhtpa/rhtpa-backend (no Deployment Context column → defaults to `upstream`; coordination guidance omitted per backward-compat rule) |

## Step 0.3 – Matrix Staleness Check

The matrix has `<!-- Last-Updated: 2026-06-28T10:00:00Z -->`. Today is 2026-12-01, so the matrix
is **156 days old**, past the 14-day threshold.

> Security matrix for streams **2.1.x** and **2.2.x** was last updated on 2026-06-28
> (156 days ago). The matrix may not reflect recent releases.
> Options: 1. Refresh now  2. Proceed anyway  3. Stop

Eval assumption: **Proceed anyway** with the current matrix. A refresh is recommended. A newer
2.1.x or 2.2.x release could change the impact table.

## Step 0.6 / 0.7 – Mode

`FULLSEND_OUTPUT_DIR` is not set, so the skill runs in **interactive mode**. Step 0.7 is skipped.

## Step 0.8 – Assign and Transition (proposed, not executed)

- Assign TC-8004 to the current user (currently Unassigned).
- Status is `New`, so transition to `Assigned` using a transition discovered dynamically.

## Step 1 – Extracted CVE Data

| Field | Value |
|---|---|
| Issue key | TC-8004 |
| Status | New (full triage path) |
| CVE ID | CVE-2026-33501 (label and summary) |
| Summary | CVE-2026-33501 h2 - Memory exhaustion via CONTINUATION frames |
| Affected component | `pscomponent:org/rhtpa-server` |
| Affected repository | rhtpa-backend (repository `backend` in Ecosystem Mappings) |
| Product version (PSIRT-claimed, summary suffix) | **none — unscoped issue** |
| Affects Versions (Jira field) | RHTPA 2.1.0, RHTPA 2.2.0 |
| Vulnerable library | h2 (Rust crate) |
| Affected version range | < 0.4.8 ("versions before 0.4.8") |
| Fixed version | 0.4.8 |
| CVSS | 7.5 (High) |
| Upstream fix PR | https://github.com/hyperium/h2/pull/812 |
| Advisory URL | https://github.com/advisories/GHSA-2026-kv8p-r3n7 (also RUSTSEC-2026-0055) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-33501 |
| Due date | 2026-08-01 (already past as of 2026-12-01) |
| Assignee | Unassigned |
| Existing comments | none |

### Stream scope resolution

The summary has **no bracketed stream suffix**, so the issue is **unscoped** and covers all
configured streams (2.1.x and 2.2.x). This means:
- Step 3: the Affects Versions correction includes every affected version in every stream.
- Step 4: there is no single stream for sibling classification.
- Step 8: Case A (cross-stream comment and preemptive tasks) does **not** apply. Case B creates
  remediation tasks only for streams that are actually affected.

### Ecosystem detection

- h2 is a Rust crate, so the ecosystem is **Cargo**. Cargo appears in both streams' Ecosystem
  Mappings tables.
- Category: **Source dependency**, which means 2 remediation tasks per affected stream.
- Lock file: `Cargo.lock`. Check command: `git show <tag>:Cargo.lock | grep -A2 'name = "h2"'`.

### Deployment context

rhtpa-backend has no Deployment Context column, so it defaults to `upstream`. Because the column
is absent, the Coordination Guidance subsection is omitted from task descriptions.

## Step 1.5 – External CVE Data Enrichment

In this eval no external calls are allowed (MITRE / OSV WebFetch not executed). This is handled
like the "Unavailable" branch:

> External CVE databases unavailable — using Jira description data only.
> Fix threshold confidence is reduced.

Fix threshold used: **h2 < 0.4.8 is affected; 0.4.8 is fixed.**

## Step 1.7 – Embargo Check

No Embargo policy URL is configured, so this step is skipped silently. CVSS 7.5 would otherwise
trigger the gate.
