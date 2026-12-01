# Step 1 – Data Extraction: TC-8021

Source: `vuln-issue-standard.md` (simulated `jira.get_issue` + `jira.get_issue_remote_links`).

> Note: the mock issue file lists the key as `TC-8001`; the task invocation targets
> `TC-8021`. The issue content is treated as TC-8021 per the task instructions.

## Step 0 – Configuration (from claude-md-security-config.md)

| Item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Component label pattern | `pscomponent:` |
| VEX Justification field | customfield_12345 |
| Upstream Affected Component field | customfield_10632 (assumed configured per task) |
| Embargo policy URL | not configured -> Step 1.7 skipped |
| ProdSec contact / account ID | not configured -> @mentions skipped |
| Version Streams | 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z) |
| Source Repositories | rhtpa-backend (no Deployment Context column -> defaults to `upstream`) |

Step 0.3 – Matrix staleness: `Last-Updated: 2026-06-28T10:00:00Z`; today is
2026-12-01 (156 days old, threshold 14). Staleness warning would be presented to the
engineer (Refresh / Proceed / Stop). For this eval, "Proceed anyway" is assumed.

Step 0.6 – `FULLSEND_OUTPUT_DIR` absent -> interactive mode.

## Extracted Fields

| Field | Value |
|---|---|
| Issue key | TC-8021 |
| CVE ID | CVE-2026-31812 (label + summary) |
| Summary | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] |
| Status | New (full triage path) |
| Affected component | `pscomponent:org/rhtpa-server` |
| Upstream Affected Component (customfield_10632) | quinn-proto |
| Product version (PSIRT-claimed) | rhtpa-2.2 (summary suffix) |
| Affects Versions (Jira field) | RHTPA 2.0.0 |
| Vulnerable library | quinn-proto |
| Affected version range | < 0.11.14 ("versions before 0.11.14") |
| Fixed version | 0.11.14 |
| CVSS | 7.5 (High) |
| Vulnerability type | Denial of service (panic via excessive STREAMS frame) |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 |
| Due date | 2026-07-15 |
| Assignee | Unassigned (Step 0.8 would assign to current user and transition New -> Assigned) |
| Existing comments | none |

## Stream Scope Resolution

- Suffix `[rhtpa-2.2]` -> stream **2.2.x** (matches configured Version Stream).
- Issue is **scoped** to 2.2.x.

## Ecosystem Detection

- quinn-proto is a Rust crate -> **Cargo** (listed in both streams' Ecosystem Mappings).
- Category: **source dependency** -> 2 remediation tasks per stream.
- Lock file: `Cargo.lock` in backend repo; upstream branch `release/0.4.z` (2.2.x),
  `release/0.3.z` (2.1.x).
- Deployment context for rhtpa-backend: `upstream` (default).

## Step 1.5 – External Enrichment

Not executed (no external calls permitted in eval). Treated as "external sources
unavailable": proceeding with Jira description data only — fix threshold confidence
reduced. Fix threshold used: **0.11.14**.

## Step 1.7 – Embargo Check

CVSS 7.5 meets the threshold, but no Embargo policy URL is configured -> skipped.

## Step 2 – Version Impact Table (simulated lock file data)

| Stream | Version | backend tag | quinn-proto | Affected (< 0.11.14)? |
|---|---|---|---|---|
| 2.1.x | 2.1.0 | v0.3.8 | 0.11.9 | YES |
| 2.1.x | 2.1.1 | v0.3.12 | 0.11.9 | YES |
| 2.2.x | 2.2.0 | v0.4.5 | 0.11.9 | YES |
| 2.2.x | 2.2.1 | v0.4.8 | 0.11.12 | YES |
| 2.2.x | 2.2.2 | v0.4.8 (retag) | same as 2.2.1 (0.11.12) | YES |
| 2.2.x | 2.2.3 | v0.4.11 | 0.11.14 | NO |
| 2.2.x | 2.2.4 | v0.4.12 | 0.11.14 | NO |

Upstream fix status (Step 2.5): the 2.2.x backend line already ships 0.11.14 since
v0.4.11, so the fix is available on `release/0.4.z`. The 2.1.x line (`release/0.3.z`)
has no evidence of a fixed version (last pinned tag ships 0.11.9).

## Step 3 – Affects Versions Correction (proposed)

- Current: RHTPA 2.0.0 (incorrect — no 2.0.x stream in the matrix; not supported by lock file evidence).
- Proposed (scoped to 2.2.x): **RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2**.
- Requires engineer confirmation and a correction comment with footnote.
