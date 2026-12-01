# Step 1 – Data Extraction: TC-8020

> Eval mode: data parsed from `vuln-issue-standard.md` (no Jira MCP calls made).
> Note: the mock file header shows key `TC-8001`; the task designates this issue as **TC-8020**, which is used throughout.

## Preconditions (Steps 0 – 0.8)

| Check | Result |
|---|---|
| Step 0.6 Fullsend mode | `FULLSEND_OUTPUT_DIR` absent → **interactive mode** |
| Step 0 Configuration | Repository Registry, Jira Configuration (TC, Cloud ID 2b9e35e3-...), Code Intelligence, Security Configuration (Product Lifecycle, Version Streams, Source Repositories) all present → valid |
| Jira version prefix | `RHTPA` |
| Vulnerability issue type ID | `10024` |
| Component label pattern | `pscomponent:` |
| VEX Justification field | `customfield_12345` (configured) |
| Upstream Affected Component field | `customfield_10632` (assumed configured per task) |
| Embargo policy URL | Not configured → Step 1.7 skipped |
| ProdSec contact / account ID | Not configured → @mentions skipped silently |
| Step 0.3 Matrix staleness | `Last-Updated: 2026-06-28T10:00:00Z` → **156 days old** (> 14-day threshold). Warning raised: options Refresh now / Proceed anyway / Stop. For this eval, proceeding with the current matrix. |
| Step 0.8 Assign/transition | Status is `New` → would assign to current user and transition to `Assigned` (requires confirmation; not executed in eval) |

## Extracted CVE Data

| Field | Value |
|---|---|
| Issue key | TC-8020 |
| CVE ID | CVE-2026-31812 (label + summary) |
| Summary | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] |
| Status | New |
| Affected component | `pscomponent:org/rhtpa-server` |
| Upstream Affected Component (customfield_10632) | `quinn-proto` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` |
| Affects Versions (Jira field) | RHTPA 2.0.0 |
| Vulnerable library | quinn-proto |
| Affected version range | < 0.11.14 ("versions before 0.11.14") |
| Fixed version | 0.11.14 |
| CVSS | 7.5 (High) |
| Vulnerability class | Denial of service (panic via excessive STREAMS frame) |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 |
| Due date | 2026-07-15 (already past as of 2026-12-01) |
| Assignee | Unassigned |
| Existing comments | None |

## Stream Scope Resolution

- Suffix `[rhtpa-2.2]` → stream **2.2.x** (matches Version Streams table, Konflux repo `rhtpa-release.0.4.z`).
- Issue is **stream-scoped** to 2.2.x.

## Ecosystem Detection

- quinn-proto is a Rust crate → **Cargo** (listed in both streams' Ecosystem Mappings).
- Category: **source dependency** → 2 remediation tasks per affected stream.
- Lock file: `Cargo.lock` in `backend` repo; check command `git show <tag>:Cargo.lock`.

## Deployment Context

- Affected repository: rhtpa-backend. Source Repositories table has no Deployment Context column → default **upstream**.

## Step 1.5 – External Enrichment

- MITRE / OSV not queried (eval forbids external calls). Proceeding with Jira description data only.
- ⚠ External CVE databases unavailable — fix threshold confidence is reduced. Threshold used: **< 0.11.14, fixed in 0.11.14**.

## Step 1.7 – Embargo Check

- Severity 7.5 meets threshold, but no Embargo policy URL configured → step skipped silently.

## Step 2 – Version Impact Analysis (from simulated lock file data)

| Stream | Version | backend tag | quinn-proto | Affected? |
|---|---|---|---|---|
| 2.1.x | 2.1.0 | v0.3.8 | 0.11.9 | YES |
| 2.1.x | 2.1.1 | v0.3.12 | 0.11.9 | YES |
| 2.2.x | 2.2.0 | v0.4.5 | 0.11.9 | YES |
| 2.2.x | 2.2.1 | v0.4.8 | 0.11.12 | YES |
| 2.2.x | 2.2.2 | v0.4.8 (retag) | same as 2.2.1 (0.11.12) | YES |
| 2.2.x | 2.2.3 | v0.4.11 | 0.11.14 | NO (fixed) |
| 2.2.x | 2.2.4 | v0.4.12 | 0.11.14 | NO (fixed) |

- Development stream: not determinable without Jira unreleased-version data (not available in eval).
- Upstream fix status (Step 2.5): the 2.2.x line already ships 0.11.14 from v0.4.11 onward, so the latest 2.2.x release is fixed. 2.1.x (`release/0.3.z`) branch HEAD status not verifiable in eval.

## Step 3 – Affects Versions Correction (proposed)

- Current: RHTPA 2.0.0 (incorrect — 2.0.x is not a configured stream).
- Proposed for scoped stream 2.2.x: **RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2**; remove RHTPA 2.0.0.
- Cross-stream: 2.1.0 and 2.1.1 also affected (outside this issue's scope → Case A candidate).

## Steps 4–6

- Step 4 sibling/duplicate/overlap searches, Step 5 lifecycle, Step 6 already-fixed: no Jira data supplied in eval; treated as no matches / not evaluated.
