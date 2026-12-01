# Step 1 – Data Extraction: TC-8030

## Preliminary steps

- **Step 0.6 (Fullsend mode)**: `FULLSEND_OUTPUT_DIR` absent → interactive mode (eval simulation; no Jira/Git/WebFetch calls made).
- **Step 0 (Configuration)**: Security Configuration present in `claude-md-security-config.md`.
  - Project key: TC; Cloud ID: 2b9e35e3-6bd3-4cec-b838-f4249ee02432
  - Jira version prefix: RHTPA; Vulnerability issue type ID: 10024
  - Component label pattern: `pscomponent:`; VEX Justification field: customfield_12345
  - Upstream Affected Component / PS Component / Stream custom fields: not configured (Steps 4.3 and 7 skipped)
  - ProdSec contact / account ID: not configured (no @mentions)
  - Embargo policy URL: not configured (Step 1.7 skipped)
  - Version Streams: 2.1.x (rhtpa-release.0.3.z), 2.2.x (rhtpa-release.0.4.z)
  - Source Repositories: rhtpa-backend (no Deployment Context column → defaults to `upstream`; coordination guidance omitted per backward-compat rule)
- **Step 0.3 (Matrix staleness)**: `Last-Updated: 2026-06-28T10:00:00Z` — 156 days old (threshold 14 days).
  > Security matrix for streams **2.1.x** and **2.2.x** was last updated on 2026-06-28 (156 days ago). The matrix may not reflect recent releases. Options: 1. Refresh now, 2. Proceed anyway, 3. Stop.
  For this eval: **Proceed anyway** with the current matrix (any 2.1.x/2.2.x releases after 2026-06-28 are not covered).
- **Step 0.8**: Would assign TC-8030 to current user and transition New → Assigned (requires confirmation; not executed).

## Extracted fields

| Field | Value | Source |
|-------|-------|--------|
| Issue key | TC-8030 | Issue |
| Status | New (full triage path) | Issue |
| CVE ID | CVE-2026-48901 | Label + summary |
| Affected component | `pscomponent:org/rhtpa-server` → repository rhtpa-backend (`backend`) | Label |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.2.0 | `versions` field |
| Vulnerable library | h2 (Rust crate, hyperium/h2) | Description |
| Vulnerability | HTTP/2 CONTINUATION flood (unbounded CONTINUATION frames → memory/CPU DoS) | Description |
| Affected version range | "versions prior to the fix" — **imprecise, no numeric threshold** | Description |
| Fixed version | "see advisory" — **not stated** | Description |
| CVSS | 7.5 (High) | Description |
| Upstream fix PR | https://github.com/hyperium/h2/pull/800 | Remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-r7f2-kk9p ; https://rustsec.org/advisories/RUSTSEC-2026-0089.html | Remote links / references |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-48901 | Remote links |
| Due date | 2026-08-01 (already past as of 2026-12-01) | `duedate` |
| Existing comments | none | Comments |
| Assignee | Unassigned | Issue |

**Critical field note:** the Jira description does not provide a parsable affected range or
fixed version. The range is resolved by Step 1.5 external enrichment (MITRE + OSV both report
fix at 0.4.8), so execution does not need to stop for engineer input.

## Stream scope resolution

- Suffix `[rhtpa-2.2]` → stream **2.2.x** (matches Version Streams row `2.2.x` / `rhtpa-release.0.4.z`).
- Issue is **scoped** to 2.2.x. Steps 3–4 and Case B apply to 2.2.x only; 2.1.x is handled via Case A (cross-stream).

## Ecosystem detection

- h2 is a Rust crate → **Cargo** (listed in both streams' Ecosystem Mappings).
- Category: **source dependency** → 2 remediation tasks per affected stream.
- Lock file: `Cargo.lock`; check command: `git show <tag>:Cargo.lock | grep -A2 'name = "h2"'`.

## Deployment context

- rhtpa-backend → no Deployment Context column in Source Repositories → default `upstream`.
  Because the column is absent, Coordination Guidance subsection is omitted from task descriptions.
