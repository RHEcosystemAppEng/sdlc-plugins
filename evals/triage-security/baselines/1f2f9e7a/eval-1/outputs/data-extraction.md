# TC-8001 — Data Extraction

> Eval simulation. No Jira MCP, REST, `git show`, or WebFetch call was made. Every
> Jira operation below is a **proposed** action awaiting engineer confirmation; none
> has been performed.

## Pre-flight (Steps 0.6, 0, 0.3, 0.5)

- **Step 0.6 – Mode detection:** `FULLSEND_OUTPUT_DIR` is absent, so this runs in
  **interactive mode**. Step 0.7 trusted-bundle loading (sandbox mode only) does not apply.
- **Step 0 – Configuration:** every required section is present in
  `claude-md-security-config.md`: Repository Registry, Jira Configuration (Project key `TC`,
  Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`), Code Intelligence, and Security
  Configuration (Product Lifecycle, Version Streams, Source Repositories).
  - Jira version prefix: `RHTPA`
  - Vulnerability issue type ID: `10024`
  - Component label pattern: `pscomponent:`
  - VEX Justification field: `customfield_12345`
  - Not configured: Upstream Affected Component, PS Component, Stream fields, ProdSec
    contact/account ID, and Embargo policy URL. The Deployment Context column is also absent.
- **Step 0.3 – Matrix staleness:** the matrix shows `Last-Updated: 2026-06-28T10:00:00Z`.
  Today is 2026-12-01, so the matrix is **156 days old**, past the 14-day threshold.
  Warning shown to the engineer:
  > Security matrix for streams **2.1.x / 2.2.x** was last updated on 2026-06-28 (156 days
  > ago). The matrix may not reflect recent releases. Options: 1. Refresh now, 2. Proceed
  > anyway, 3. Stop.

  For this eval the run continues as if the engineer chose **Proceed anyway**. Any 2.2.x or
  2.1.x release after 2026-06-28 is missing from this analysis.
- **Step 0.5 – Jira access:** not initialized (eval restriction).

## Step 0.7 – Early Assignment and Transition to Assigned (proposed)

(The skill file numbers this step **0.8**, "Assign and Transition to Assigned". It runs
before Step 1 data extraction.)

TC-8001 is **Unassigned** and in status **New**. Proposed actions, in order:

1. **Look up the current user's Jira account ID:** `jira.user_info()`
2. **Assign TC-8001 to the current user:**
   `jira.edit_issue("TC-8001", assignee=<current-user-account-id>)`
3. **Find the target transition at runtime:** `jira.get_transitions("TC-8001")`, then
   pick the transition whose target status is **Assigned** (`ASSIGNED` in the TC
   Vulnerability workflow). No transition ID or name is hardcoded.
4. **Move TC-8001 from New to Assigned:**
   `jira.transition_issue("TC-8001", <assigned-transition-id>)`.
   The issue is in New, so the transition applies. It would be skipped only if the issue
   were already in Assigned or a later status.

Why: the assignment shows who is triaging the issue, and Step 7 concurrent-triage
detection depends on it. Status: **proposed, not performed**.

## Step 1 – Parsed CVE Data

| Field | Value | Source |
|-------|-------|--------|
| Issue key | TC-8001 | Issue |
| Issue status | New (Assigned after the proposed Step 0.7 action) | Issue status |
| CVE ID | **CVE-2026-31812** | Label `CVE-2026-31812` + summary |
| Affected component | `pscomponent:org/rhtpa-server` → `org/rhtpa-server` | Label matching `pscomponent:` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.0.0 | `versions` field |
| Vulnerable library | **quinn-proto** | Description |
| Affected version range | **< 0.11.14** ("versions before 0.11.14") | Description |
| Fixed version | **0.11.14** | Description |
| Vulnerability class | DoS (panic from excessive stream count in a STREAMS frame) | Description |
| CVSS | 7.5 (High) | Description |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 | Remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) | Remote links / description |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 | Remote links |
| Due date | 2026-07-15 (already past as of 2026-12-01) | `duedate` |
| Existing comments | None | Comment history |
| Reporter | Not in the mock data. Needed for the Post-Triage summary @mention. | `reporter` |
| Security level | Not in the mock data. Read live and copied to every created Task. | `security` |

All critical fields (CVE ID, library, affected range) were parsed, so triage continues.

### Stream scope resolution

- Suffix `[rhtpa-2.2]` maps to configured Version Stream **2.2.x**
  (`git.example.com/rhtpa/rhtpa-release.0.4.z`).
- **Issue stream scope: 2.2.x (scoped).** Steps 3, 4, and 8 use this scope. Streams outside
  it go through the Case A cross-stream handling.

### Ecosystem detection

- `quinn-proto` is a Rust crate, and the component is a Rust backend service
  (`rhtpa-backend`, rust-analyzer). Ecosystem: **Cargo**.
- Cargo is in both streams' Ecosystem Mappings: repository `backend`, lock file
  `Cargo.lock`, check command `git show <tag>:Cargo.lock`.
- Classification: **Source dependency**, which means 2 remediation Tasks per stream
  (upstream backport or dependency bump, plus downstream propagation).

### Deployment context

- Affected source repository: `rhtpa-backend` (Ecosystem Mappings repository `backend`).
- The Source Repositories table has no Deployment Context column, so the context defaults
  to `upstream`. Following `remediation-templates.md`, the Coordination Guidance subsection
  is **left out** of remediation Tasks when the column is absent.

## Step 1.5 – External CVE Data Enrichment

The MITRE CVE API and OSV.dev queries were **not executed** (eval restriction: no
external calls). This is the same as the "both unavailable" path:

> ⚠ External CVE databases unavailable — using Jira description data only. Fix threshold
> confidence is reduced.

Fix threshold used in Step 2: **quinn-proto < 0.11.14 is affected; 0.11.14 is fixed** (Jira
description).

## Step 1.7 – Embargo Check

No Embargo policy URL is configured, so this step is skipped silently, even though the
CVSS of 7.5 is above the threshold.
