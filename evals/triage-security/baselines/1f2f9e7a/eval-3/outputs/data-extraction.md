# TC-8003 — Step 1 Data Extraction

## Pre-checks

| Step | Result |
|------|--------|
| 0.6 Fullsend mode detection | Interactive mode (`FULLSEND_OUTPUT_DIR` not set). Steps 0.7 / Fullsend serialization skipped. |
| 0 Validate configuration | PASS. Repository Registry, Jira Configuration (Project key `TC`, Cloud ID `2b9e35e3-6bd3-4cec-b838-f4249ee02432`), Code Intelligence, and Security Configuration (Product Lifecycle, Version Streams, Source Repositories) are all present. |
| 0.3 Matrix staleness | WARNING. Matrix `Last-Updated: 2026-06-28T10:00:00Z` is 156 days old (threshold 14 days). In a live run the engineer would be offered Refresh / Proceed / Stop. For this eval, proceeding with the current matrix. The staleness does not change the duplicate outcome. |
| 0.8 Assign / transition | Would assign TC-8003 to the current user and transition New -> Assigned (simulated; no Jira calls made). |

### Extracted Security Configuration

| Setting | Value |
|---------|-------|
| Jira version prefix | RHTPA |
| Vulnerability issue type ID | 10024 |
| Product pages URL | https://access.example.com/product-life-cycle/rhtpa |
| Component label pattern | `pscomponent:` |
| VEX Justification field | customfield_12345 |
| Upstream Affected Component field | Not configured (Step 4.3 and Step 7 skipped) |
| ProdSec contact / account ID | Not configured (no @mentions) |
| Embargo policy URL | Not configured (Step 1.7 skipped) |
| Version Streams | 2.1.x (`rhtpa-release.0.3.z`), 2.2.x (`rhtpa-release.0.4.z`) |
| Source Repositories | rhtpa-backend — no Deployment Context column, defaults to `upstream` |

## Parsed CVE Data

| Field | Value |
|-------|-------|
| Issue key | TC-8003 |
| Status | New |
| CVE ID | CVE-2026-31812 (label and summary) |
| Affected component | `pscomponent:org/rhtpa-server` |
| Product version (PSIRT-claimed) | `[rhtpa-2.2]` |
| Affects Versions (Jira field) | RHTPA 2.2.0 |
| Vulnerable library | quinn-proto |
| Affected version range | < 0.11.14 ("versions before 0.11.14") |
| Fixed version | 0.11.14 |
| CVSS | 7.5 (High) |
| Vulnerability type | Denial of service (panic on excessive STREAMS frame stream count) |
| Upstream fix PR | None in remote links |
| Advisory URL | https://github.com/advisories/GHSA-2026-qp73-x4mq |
| CVE record URL | https://www.cve.org/CVERecord?id=CVE-2026-31812 |
| Additional reference | https://rustsec.org/advisories/RUSTSEC-2026-0042.html |
| Due date | 2026-07-15 |
| Assignee | Unassigned |
| Existing comments | None |

## Stream Scope Resolution

- Suffix `[rhtpa-2.2]` maps to configured Version Stream **2.2.x** (`git.example.com/rhtpa/rhtpa-release.0.4.z`).
- Issue is **scoped** to stream 2.2.x.

## Ecosystem Detection

- quinn-proto is a Rust crate, so the ecosystem is **Cargo** (listed in the 2.2.x Ecosystem Mappings, lock file `Cargo.lock`, repo `backend`, upstream branch `release/0.4.z`).
- Category: source dependency (2 remediation tasks per stream, if remediation were needed).
- Deployment context: rhtpa-backend -> `upstream` (default).

## Step 1.5 — External CVE Enrichment

Not executed (external calls prohibited in this eval). The Jira description threshold (< 0.11.14, fixed in 0.11.14) is used and confidence is reduced:
"External CVE databases unavailable. Using Jira description data only. Fix threshold confidence is reduced."

## Step 1.7 — Embargo Check

CVSS 7.5 is at or above the threshold, but no Embargo policy URL is configured, so the step is skipped silently.

## Step 2 — Version Impact Analysis (simulated `git show <tag>:Cargo.lock` from mock data)

| Stream | Version | Backend tag | quinn-proto | Affected (< 0.11.14)? | Notes |
|--------|---------|-------------|-------------|-----------------------|-------|
| 2.1.x | 2.1.0 | v0.3.8 | 0.11.9 | YES | Outside TC-8003 scope |
| 2.1.x | 2.1.1 | v0.3.12 | 0.11.9 | YES | Outside TC-8003 scope |
| 2.2.x | 2.2.0 | v0.4.5 | 0.11.9 | YES | |
| 2.2.x | 2.2.1 | v0.4.8 | 0.11.12 | YES | |
| 2.2.x | 2.2.2 | v0.4.8 | 0.11.12 | YES | Same as 2.2.1 (backend retag) |
| 2.2.x | 2.2.3 | v0.4.11 | 0.11.14 | NO | Ships the fixed version |
| 2.2.x | 2.2.4 | v0.4.12 | 0.11.14 | NO | Ships the fixed version |

Development stream (Step 2.2) and upstream branch fix status (Step 2.5) were not checked because Jira and git access are prohibited in this eval. The mock data has `release/0.4.z` at v0.4.11 or later with 0.11.14, so the fix is already shipped in 2.2.3+.

**Stream-scoped (2.2.x) affected versions:** RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2.

## Step 3 — Affects Versions Comparison (informational)

- Current: `[RHTPA 2.2.0]`. Proposed (scoped): `[RHTPA 2.2.0, RHTPA 2.2.1, RHTPA 2.2.2]`. The PSIRT value is correct but incomplete.
- Because Step 4 finds that TC-8003 duplicates TC-7999, the correction is **not applied to TC-8003**. It goes to TC-7999 instead (see duplicate-check.md).
