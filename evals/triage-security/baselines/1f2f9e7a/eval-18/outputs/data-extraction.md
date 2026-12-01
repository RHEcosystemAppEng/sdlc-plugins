# Step 1 – Data Extraction: TC-8001 (re-run)

Source: simulated `jira.get_issue(TC-8001)` and `jira.get_issue_remote_links(TC-8001)`
(from `vuln-issue-standard-already-triaged.md`). No live Jira calls were made.

## Step 0 – Configuration (from claude-md-security-config.md)

| Item | Value |
|---|---|
| Project key | TC |
| Cloud ID | 2b9e35e3-6bd3-4cec-b838-f4249ee02432 |
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Component label pattern | `pscomponent:` |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| VEX Justification field | customfield_12345 |
| Upstream Affected Component / PS Component / Stream fields | Not configured in Security Configuration (values exist on the issue but the config omits the field IDs, so Steps 4.3 and 7 are skipped) |
| Embargo policy URL | Not configured (Step 1.7 skipped) |
| ProdSec contact / account ID | Not configured (no @mentions) |
| Version Streams | 2.1.x → rhtpa-release.0.3.z; 2.2.x → rhtpa-release.0.4.z |
| Source Repositories | rhtpa-backend (no Deployment Context column → defaults to `upstream`) |

Mode: interactive (`FULLSEND_OUTPUT_DIR` not set). Steps 0.7 Fullsend input does not apply.

## Extracted CVE data

| Field | Value | Source |
|---|---|---|
| Issue key | TC-8001 | Issue |
| CVE ID | CVE-2026-31812 | Label `CVE-2026-31812` + summary |
| Affected component | `pscomponent:org/rhtpa-server` | Label matching `pscomponent:` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` | Summary suffix |
| Issue stream scope | **2.2.x** (scoped) | Suffix `rhtpa-2.2` matched to Version Streams row `2.2.x` |
| Affects Versions (current Jira field) | RHTPA 2.2.0, RHTPA 2.2.1 | `versions` field (already corrected by prior run) |
| Vulnerable library | quinn-proto | Description |
| Ecosystem | Cargo (source dependency → 2 tasks per stream) | Library is a Rust crate; Cargo row in Ecosystem Mappings |
| Affected version range | < 0.11.14 ("versions before 0.11.14") | Description |
| Fixed version | 0.11.14 | Description |
| CVSS / severity | 7.5 (High) | Description |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 | Remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) | Remote links / description references |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 | Remote links |
| Due date | 2026-07-15 | `duedate` |
| Status | In Progress | Issue status |
| Assignee | engineer-a@example.com | Issue |
| Labels | CVE-2026-31812, pscomponent:org/rhtpa-server, **ai-cve-triaged** | Issue |
| Upstream Affected Component (issue value) | quinn-proto | customfield_10632 |
| PS Component (issue value) | pscomponent:org/rhtpa-server | customfield_10669 |
| Stream (issue value) | rhtpa-2.2 | customfield_10832 |
| Deployment context | upstream (default) | Source Repositories (no column) |
| Existing issue links | Depend → TC-8100 (upstream backport, In Progress); Depend → TC-8101 (downstream propagation, Open; TC-8101 Blocks TC-8100 relationship recorded) | `issuelinks` |
| Existing comments | (1) `[sdlc-workflow] Description digest: sha256-md:a1b2...a1b2` (2026-07-01T10:00Z); (2) Post-triage summary with Comment Footnote (2026-07-01T10:01Z) | Comment history |

All critical fields (CVE ID, library, affected range) parsed successfully – no engineer input needed.

## Step 1.5 – External enrichment (simulated)

MITRE/OSV were not queried (no external calls permitted in this eval). The Jira
description threshold (< 0.11.14, fixed 0.11.14) is used as the fix threshold,
with reduced confidence noted.

## Step 1.7 – Embargo check

Skipped: no Embargo policy URL configured (CVSS 7.5 would otherwise trigger the gate).

## Step 0.3 – Matrix staleness

`<!-- Last-Updated: 2026-06-28T10:00:00Z -->` vs today 2026-12-01 → **156 days old**
(> 14-day threshold). Interactive mode would warn and offer Refresh / Proceed / Stop.
For this eval: proceed with the current matrix.

## Step 2 – Version impact (re-verified from simulated `git show <tag>:Cargo.lock`)

| Stream | Version | backend tag | quinn-proto | Affected (< 0.11.14)? |
|---|---|---|---|---|
| 2.1.x | 2.1.0 | v0.3.8 | 0.11.9 | YES (out of this issue's scope) |
| 2.1.x | 2.1.1 | v0.3.12 | 0.11.9 | YES (out of this issue's scope) |
| 2.2.x | 2.2.0 | v0.4.5 | 0.11.9 | YES |
| 2.2.x | 2.2.1 | v0.4.8 | 0.11.12 | YES |
| 2.2.x | 2.2.2 | v0.4.8 (retag of 2.2.1) | 0.11.12 (same as 2.2.1) | **YES** |
| 2.2.x | 2.2.3 | v0.4.11 | 0.11.14 | NO |
| 2.2.x | 2.2.4 | v0.4.12 | 0.11.14 | NO |

Development stream (Step 2.2): cannot be determined without live Jira version
discovery; not evaluated in this eval.
