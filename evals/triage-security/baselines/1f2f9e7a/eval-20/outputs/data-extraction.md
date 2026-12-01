# Step 1 – Data Extraction (TC-8001)

Source: mock Jira issue `vuln-issue-standard.md`. In the eval, this stands in for
`jira.get_issue` and `jira.get_issue_remote_links`.

## Extracted CVE data

| Field | Value | Source |
|-------|-------|--------|
| Issue key | TC-8001 | Issue |
| Status | New (full triage path) | Issue status |
| CVE ID | CVE-2026-31812 | Label `CVE-2026-31812` and summary text |
| Affected component | `org/rhtpa-server` | Label `pscomponent:org/rhtpa-server` (pattern `pscomponent:`) |
| Product version (PSIRT-claimed) | rhtpa-2.2 | Summary suffix `[rhtpa-2.2]` |
| Affects Versions (Jira field) | RHTPA 2.0.0 | Jira `versions` field |
| Vulnerable library | quinn-proto | Description |
| Affected version range | < 0.11.14 ("versions before 0.11.14") | Description |
| Fixed version | 0.11.14 | Description |
| Severity | CVSS 7.5 (High) | Description |
| Vulnerability type | Denial of service (panic on excessive stream count in STREAMS frame) | Description |
| Upstream fix PR | https://github.com/quinn-rs/quinn/pull/2048 (quinn-rs/quinn#2048) | Remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq | Remote links |
| Additional advisory | https://rustsec.org/advisories/RUSTSEC-2026-0042.html | Description references |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 | Remote links |
| Due date | 2026-07-15 | Issue `duedate` |
| Assignee | Unassigned | Issue |
| Existing comments | None | Comment history |

All critical fields (CVE ID, library, affected range) were parsed. No engineer input is needed.

## Stream scope resolution

| Item | Value |
|------|-------|
| Summary suffix | `[rhtpa-2.2]` |
| Mapped Version Stream | **2.2.x** (git.example.com/rhtpa/rhtpa-release.0.4.z) |
| Issue stream scope | **Scoped** to 2.2.x |

## Ecosystem detection

| Item | Value |
|------|-------|
| Ecosystem | Cargo (Rust crate) |
| Listed in stream Ecosystem Mappings? | Yes (Cargo / backend / `Cargo.lock`) for both 2.1.x and 2.2.x |
| Category | Source dependency: 2 remediation tasks per affected stream |
| Lock file / check command | `Cargo.lock` / `git show <tag>:Cargo.lock` |

## Deployment context

The Source Repositories table has no Deployment Context column, so all repos default
to `upstream`. The component `org/rhtpa-server` does not match any Source Repositories
entry by name (only `rhtpa-backend` is listed), which also gives the default:
**upstream**.

## Early observations for later steps (not acted on here)

- The PSIRT-assigned Affects Versions value `RHTPA 2.0.0` does not match the issue's
  stream scope (2.2.x), and no 2.0.x stream is configured. Step 3 should correct it
  based on lock file evidence.
- CVSS 7.5 is at or above the Step 1.7 threshold, but the mock CLAUDE.md has no
  Embargo policy URL configured. Step 1.7 would therefore be skipped.
