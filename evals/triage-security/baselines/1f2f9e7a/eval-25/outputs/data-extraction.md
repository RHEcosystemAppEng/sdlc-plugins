# Step 1 – Data Extraction: TC-8040

> Source: `vuln-issue-standard.md` (mock Jira issue data). The mock file's header shows
> key `TC-8001`; the triage target requested is **TC-8040**. That data is used here for TC-8040.
> No Jira MCP, git, or external calls were made.

## Pre-flight (Steps 0 – 0.8)

| Step | Result |
|------|--------|
| 0.6 Fullsend Mode Detection | Interactive mode (`FULLSEND_OUTPUT_DIR` not set) |
| 0 Validate Configuration | PASS. Repository Registry, Jira Configuration (Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`), Code Intelligence, and Security Configuration (Product Lifecycle, Version Streams, Source Repositories) are all present |
| Extracted config | Jira version prefix `RHTPA`; Vulnerability issue type ID `10024`; Component label pattern `pscomponent:`; VEX Justification field `customfield_12345`; Product pages URL `https://access.example.com/product-life-cycle/rhtpa`; Embargo policy URL: not configured; Upstream Affected Component field: not configured |
| 0.3 Matrix Staleness Check | WARNING: both streams' matrix timestamp is `2026-06-28T10:00:00Z`, which is 156 days old (threshold is 14 days). In a live run I would show the Refresh / Proceed / Stop choice. It is not the reason triage stops here (see the ecosystem detection section) |
| 0.5 / 0.8 Jira access, assign + transition | Skipped in this eval (no external calls). In a live run: assign to the current user and move from New to Assigned |

## Extracted CVE Data

| Field | Value |
|-------|-------|
| Issue key | TC-8040 |
| Summary | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] |
| Issue type / Status | Vulnerability / New (full triage path) |
| CVE ID | CVE-2026-31812 (from label and summary) |
| Affected component | `pscomponent:org/rhtpa-server` |
| Product version (PSIRT-claimed) | `rhtpa-2.2` (summary suffix) |
| Affects Versions (Jira field) | RHTPA 2.0.0. This does not match the `[rhtpa-2.2]` suffix. Step 3 would correct it, but triage stops before then |
| Vulnerable library | quinn-proto |
| Affected version range | versions before 0.11.14 (`< 0.11.14`) |
| Fixed version | 0.11.14 |
| CVSS | 7.5 (High) |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq (also RUSTSEC-2026-0042) |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 |
| Due date | 2026-07-15 |
| Assignee | Unassigned |
| Existing comments | None |

All critical fields (CVE ID, library, affected range) were parsed.

## Stream Scope Resolution

| Item | Value |
|------|-------|
| Summary suffix | `[rhtpa-2.2]` |
| Mapped stream | `2.2.x` (Konflux repo `git.example.com/rhtpa/rhtpa-release.0.4.z`) |
| Issue stream scope | **Scoped to 2.2.x** |

## Ecosystem Detection

| Item | Value |
|------|-------|
| Detected ecosystem | **Go modules** (the resolution this eval scenario requires) |
| Supported ecosystems, stream 2.1.x (Ecosystem Mappings table) | Cargo, RPM |
| Supported ecosystems, stream 2.2.x (Ecosystem Mappings table) | Cargo, RPM |
| Listed in Ecosystem Mappings? | **NO**. Neither stream has a Go modules row |
| Ecosystem classification category | Undefined. Go modules is in neither the Source dependency (Cargo, npm) nor the System package (RPM) category |
| Lock file / check command | None configured. There is no `go.sum`/`go.mod` mapping, so no lock file can be inspected |
| Result | **UNSUPPORTED ECOSYSTEM: automated triage stopped** |

Note: the library name (quinn-proto) and the RUSTSEC advisory point to Cargo. The
eval scenario says to treat detection as Go modules, so the unsupported-ecosystem
path is followed.

## Deployment Context Lookup

| Item | Value |
|------|-------|
| Affected repository | rhtpa-backend (the only Source Repository; maps to the `backend` repository in the matrix) |
| Deployment context | `upstream` (default: the Source Repositories table has no Deployment Context column) |

## Execution Status

Triage stopped at Step 1 (Ecosystem detection). Steps 1.5 to 8 were **not executed**:

- No external CVE enrichment (MITRE/OSV)
- No embargo gate. Step 1.7 would be skipped anyway because no Embargo policy URL is configured
- No version impact analysis or lock file inspection
- No Affects Versions correction
- No duplicate, lifecycle, already-fixed, concurrent-triage, or release Jira checks
- No remediation tasks created
- No Jira mutations proposed or made, and no `ai-cve-triaged` label added

See `unsupported-ecosystem.md` for the notification shown to the user.
