# Step 1 – Data Extraction: TC-8001

Mode: interactive (FULLSEND_OUTPUT_DIR not set). Simulated eval: Jira/WebFetch/git calls are replaced by the provided mock files.

## Pre-flight (Steps 0 – 0.8)

| Check | Result |
|-------|--------|
| Step 0 – Configuration | PASS. Repository Registry, Jira Configuration (Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`), Code Intelligence, and Security Configuration (Product Lifecycle, Version Streams, Source Repositories) are all present. |
| Jira version prefix | `RHTPA` |
| Vulnerability issue type ID | `10024` |
| Component label pattern | `pscomponent:` |
| VEX Justification field | `customfield_12345` (configured) |
| Upstream Affected Component field | Not configured. Steps 4.3, 7 and 7.5.3 are skipped. |
| ProdSec contact / Jira account ID | Not configured. No ProdSec @mentions. |
| Embargo policy URL | Not configured. Step 1.7 is skipped. |
| Deployment Context column | Absent from Source Repositories. Defaults to `upstream`, and the Coordination Guidance subsection is left out of task descriptions (backward-compatibility rule). |
| Step 0.3 – Matrix staleness | WARNING. The matrix has `Last-Updated: 2026-06-28T10:00:00Z`, which is 156 days before today (2026-12-01) and past the 14-day threshold. In a live run I would offer Refresh / Proceed / Stop. For this eval I chose **Proceed anyway** with the current matrix. |
| Step 0.8 – Assign + transition | Status is `New`. Planned: assign TC-8001 to the current user and move it to `Assigned` using a transition found at runtime. Not executed (eval). |

## Extracted CVE Data

| Field | Value | Source |
|-------|-------|--------|
| Issue key | TC-8001 | Issue |
| CVE ID | CVE-2026-31812 | Label `CVE-2026-31812` and summary |
| Summary | CVE-2026-31812 quinn-proto - Panic on large stream counts [rhtpa-2.2] | Issue summary |
| Status | New | Issue |
| Affected component | `pscomponent:org/rhtpa-server` | Component label |
| Product version (PSIRT-claimed) | `rhtpa-2.2` | Summary suffix |
| Affects Versions (Jira field) | RHTPA 2.0.0 | `versions` field |
| Vulnerable library | quinn-proto (Rust crate) | Description |
| Affected version range | < 0.11.14 ("versions before 0.11.14") | Description |
| Fixed version | 0.11.14 | Description |
| Severity | CVSS 7.5 (High), DoS | Description |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 | Remote link |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq | Remote link |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 | Remote link |
| Additional reference | https://rustsec.org/advisories/RUSTSEC-2026-0042.html | Description references |
| Due date | 2026-07-15 (already past as of 2026-12-01) | `duedate` |
| Assignee | Unassigned | Issue |
| Existing comments | None | Comment history |

All critical fields (CVE ID, library, affected range) were parsed. No engineer input is needed.

## Stream Scope Resolution

| Item | Value |
|------|-------|
| Summary suffix | `[rhtpa-2.2]` |
| Mapped stream | **2.2.x** (`git.example.com/rhtpa/rhtpa-release.0.4.z`) |
| Scope | **Scoped** to a single stream. Steps 3–4 and Case A use scoped behavior. |

## Ecosystem Detection

| Item | Value |
|------|-------|
| Ecosystem | **Cargo** (quinn-proto is a Rust crate) |
| Listed in stream Ecosystem Mappings? | Yes, for both 2.1.x and 2.2.x |
| Category | Source dependency: 2 remediation tasks per stream |
| Lock file / check command | `Cargo.lock` / `git show <tag>:Cargo.lock \| grep -A2 'name = "quinn-proto"'` |
| Repository (Ecosystem Mappings) | `backend` → Source Repository `rhtpa-backend` (https://github.com/rhtpa/rhtpa-backend) |

## Deployment Context

| Repository | Deployment Context |
|------------|--------------------|
| rhtpa-backend | `upstream` (default, because the column is absent) |

## Step 1.5 – External CVE Data Enrichment

The MITRE CVE API (`https://cveawg.mitre.org/api/cve/CVE-2026-31812`) and OSV.dev (`https://api.osv.dev/v1/vulns/CVE-2026-31812`) were **not queried**, because this eval forbids external calls. Both are treated as unavailable:

> External CVE databases unavailable — using Jira description data only. Fix threshold confidence is reduced.

| Source | Affected range | Fixed version |
|--------|----------------|---------------|
| Jira description | < 0.11.14 | 0.11.14 |
| MITRE CVE API | unavailable (not queried) | — |
| OSV.dev | unavailable (not queried) | — |

**Fix threshold used in Step 2: quinn-proto < 0.11.14 is affected; 0.11.14 or later is fixed.**

## Step 1.7 – Embargo Check

Skipped. CVSS 7.5 meets the High threshold, but no Embargo policy URL is configured.
